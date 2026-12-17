"""WebRTC stats from livekit rtc's Room.get_rtc_stats(), as plain dicts. Read-only: measuring, never acting on them.

Used by echo_session.py (the raw loopback's per-second report) and test_loopback.py (per-iteration deltas, --probe).
Imports only livekit.rtc's generated stats protos.

  reports(stats)           both peer connections' reports in one list (see its note: one PC can carry both ways).
  inbound_audio(reports)   the audio we RECEIVE: loss, jitter, the jitter buffer, and NetEq's
                           concealment and time-stretch counters (inserted_for_deceleration = audio stretched longer,
                           removed_for_acceleration = audio squeezed shorter while the buffer adapts).
  outbound_audio(reports)  the audio we SEND: packets, the SFU's view (remote-inbound-rtp RTT, loss).
  selected_pair(reports)   the ICE candidate pair in use on one peer connection: types (host / srflx / prflx / relay),
                           protocol, the TURN url if relayed, and its STUN round-trip times.
"""
from typing import Dict, Iterable, List, Optional

from livekit.rtc._proto import stats_pb2

CANDIDATE_TYPES = {v.number: v.name.lower() for v in stats_pb2.IceCandidateType.DESCRIPTOR.values}
RELAY_PROTOCOLS = {v.number: v.name.replace("TRANSPORT_", "").lower()
                   for v in stats_pb2.IceServerTransportProtocol.DESCRIPTOR.values}
INBOUND_COUNTERS = ("packets_received", "packets_lost", "concealed_samples", "silent_concealed_samples",
                    "concealment_events", "inserted_for_deceleration", "removed_for_acceleration",
                    "jitter_buffer_delay_s", "jitter_buffer_emitted", "total_samples_received")


def reports(stats) -> List:
    """Every report of a Room.get_rtc_stats() result. livekit rtc 1.2.1 can run ONE peer connection for both
    directions: then all reports, inbound audio included, are in publisher_stats and subscriber_stats is empty. So
    callers search both lists instead of assuming received audio is under subscriber_stats."""
    return list(stats.publisher_stats) + list(stats.subscriber_stats)


def _kind(r) -> str:
    return r.stream.kind


def inbound_audio(reports: Iterable) -> Optional[Dict]:
    """The first audio inbound-rtp in `reports` (from reports(stats)) -> counters (cumulative) and current values."""
    for r in reports:
        if r.WhichOneof("stats") != "inbound_rtp":
            continue
        x = r.inbound_rtp
        if _kind(x) != "audio":
            continue
        i = x.inbound
        return {
            "packets_received": x.received.packets_received, "packets_lost": x.received.packets_lost,
            "jitter_ms": x.received.jitter * 1000,
            "concealed_samples": i.concealed_samples, "silent_concealed_samples": i.silent_concealed_samples,
            "concealment_events": i.concealment_events,
            "inserted_for_deceleration": i.inserted_samples_for_deceleration,
            "removed_for_acceleration": i.removed_samples_for_acceleration,
            "jitter_buffer_delay_s": i.jitter_buffer_delay, "jitter_buffer_emitted": i.jitter_buffer_emitted_count,
            "jitter_buffer_target_ms": (1000 * i.jitter_buffer_target_delay / i.jitter_buffer_emitted_count
                                        if i.jitter_buffer_emitted_count else None),
            "total_samples_received": i.total_samples_received,
        }
    return None


def inbound_delta(before: Optional[Dict], after: Optional[Dict]) -> Optional[Dict]:
    """after - before for the counters, plus the average jitter-buffer delay over the interval (ms)."""
    if not after:
        return None
    b = before or {k: 0 for k in INBOUND_COUNTERS}
    d = {k: after[k] - b.get(k, 0) for k in INBOUND_COUNTERS}
    d["jitter_buffer_ms"] = (1000 * d["jitter_buffer_delay_s"] / d["jitter_buffer_emitted"]
                             if d["jitter_buffer_emitted"] else None)
    d["jitter_ms"] = after["jitter_ms"]
    return d


def outbound_audio(reports: Iterable) -> Optional[Dict]:
    """The first audio outbound-rtp in `reports` (from reports(stats)), with the SFU's remote-inbound view if present."""
    reports = list(reports)
    out = None
    for r in reports:
        if r.WhichOneof("stats") == "outbound_rtp" and _kind(r.outbound_rtp) == "audio":
            o = r.outbound_rtp
            out = {"packets_sent": o.sent.packets_sent, "bytes_sent": o.sent.bytes_sent,
                   "target_bitrate": o.outbound.target_bitrate}
            break
    if out is None:
        return None
    for r in reports:
        if r.WhichOneof("stats") == "remote_inbound_rtp" and _kind(r.remote_inbound_rtp) == "audio":
            ri = r.remote_inbound_rtp
            out.update({"sfu_packets_lost": ri.received.packets_lost, "sfu_jitter_ms": ri.received.jitter * 1000,
                        "sfu_rtt_ms": ri.remote_inbound.round_trip_time * 1000,
                        "sfu_rtt_measurements": ri.remote_inbound.round_trip_time_measurements})
    return out


def selected_pair(reports: Iterable) -> Optional[Dict]:
    """The selected ICE candidate pair of one peer connection (publisher_stats or subscriber_stats). None: no
    transport report or no pair selected yet."""
    reports = list(reports)
    by_id: Dict[str, object] = {}
    transport = None
    for r in reports:
        kind = r.WhichOneof("stats")
        if kind == "transport":
            transport = r.transport.transport
        elif kind in ("candidate_pair", "local_candidate", "remote_candidate"):
            by_id[getattr(r, kind).rtc.id] = getattr(r, kind)
    if transport is None or not transport.selected_candidate_pair_id:
        return None
    pair = by_id.get(transport.selected_candidate_pair_id)
    if pair is None:
        return None
    p = pair.candidate_pair

    def cand(cid: str) -> Dict:
        c = by_id.get(cid)
        if c is None:
            return {"type": "?"}
        c = c.candidate
        return {"type": CANDIDATE_TYPES.get(c.candidate_type, str(c.candidate_type)), "protocol": c.protocol,
                "address": c.address, "port": c.port, "url": c.url or None,
                "relay_protocol": RELAY_PROTOCOLS.get(c.relay_protocol) if CANDIDATE_TYPES.get(c.candidate_type) == "relay" else None}

    return {
        "state": stats_pb2.IceCandidatePairState.Name(p.state), "nominated": p.nominated,
        "local": cand(p.local_candidate_id), "remote": cand(p.remote_candidate_id),
        "current_rtt_ms": p.current_round_trip_time * 1000,
        "avg_rtt_ms": (1000 * p.total_round_trip_time / p.responses_received) if p.responses_received else None,
        "stun_responses": p.responses_received,
        "pair_changes": transport.selected_candidate_pair_changes,
        "ice_state": stats_pb2.IceTransportState.Name(transport.ice_state),
    }


def all_pairs(reports: Iterable) -> List[Dict]:
    """Every candidate pair with its state and RTT (to show what ICE tried, not only what it picked)."""
    out = []
    for r in reports:
        if r.WhichOneof("stats") == "candidate_pair":
            p = r.candidate_pair.candidate_pair
            out.append({"id": r.candidate_pair.rtc.id, "state": stats_pb2.IceCandidatePairState.Name(p.state),
                        "nominated": p.nominated, "current_rtt_ms": p.current_round_trip_time * 1000})
    return out
