import os
import re
import ast
import json
import time
import asyncio
import logging
import requests
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Load environment variables (force override so running server process picks up .env updates)
load_dotenv(override=True)

# Logging setup
logger = logging.getLogger("voyageai.vertex")

def _extract_msg_attr(m: Any, attr: str, default: str = "") -> str:
    if isinstance(m, dict):
        return str(m.get(attr, default) or default)
    if hasattr(m, attr):
        val = getattr(m, attr)
        return str(val if val is not None else default)
    return default

def _resolve_model_name(requested_model: Optional[str] = None) -> str:
    model = requested_model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    if not model or model in ("gemini-flash-latest", "gemini-1.5-flash", "gemini-2.0-flash", "gemini-3.6-flash"):
        return "gemini-3.5-flash-lite"
    return model


class AIProviderInterface(ABC):
    @abstractmethod
    def generate_swap_recommendations(self, current_activity: Dict[str, Any], trip_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generates 3 structured alternative recommendation cards to replace an activity.
        """
        pass

    @abstractmethod
    def generate_chat_response(self, messages: List[Dict[str, str]], trip_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates contextual AI Concierge response using trip context and bounded message history.
        """
        pass

    @abstractmethod
    def generate_day_optimization(self, day_info: Dict[str, Any], activities: List[Dict[str, Any]], goal: str) -> List[Dict[str, Any]]:
        """
        Optimizes activity order and time slots for a day.
        """
        pass

    @abstractmethod
    def generate_budget_rebalance(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Proposes replacement / removal candidates that move a trip's planned activity cost toward a new budget.
        context: see budget_rebalance.build_ai_context. Returns {"candidates": [{activityId, kind, replacement?, reason}]}.
        The server (budget_rebalance.py) validates every candidate; nothing here is trusted.
        """
        pass

    @abstractmethod
    def generate_weather_replan(self, forecast: Dict[str, Any], activities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Identifies weather-affected activities and suggests indoor replacements.
        """
        pass

    @abstractmethod
    def generate_refinement_actions(self, instruction: str, current_itinerary: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Converts natural language refinement instructions into structured itinerary mutation actions.
        """
        pass

class MockAIProvider(AIProviderInterface):
    """
    Development & Fallback Provider.
    Generates structured, destination-tailored activities adhering to AI prompt rules.
    Guarantees deterministic dates, chronological activity ordering, unique titles, and specific locations.
    """
    def generate_swap_recommendations(self, current_activity: Dict[str, Any], trip_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        dest_name = (trip_context.get("destination") or {}).get("name") or "Kolkata"
        is_kolkata = "kolkata" in dest_name.lower() or "calcutta" in dest_name.lower()
        is_goa = "goa" in dest_name.lower()

        if is_kolkata:
            return [
                {
                    "id": "swap_rec_1",
                    "name": "Indian Museum",
                    "description": "Explore India's oldest and largest museum featuring rare antiques and artifacts.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "10:00 AM",
                    "durationMinutes": 120,
                    "locationName": "Indian Museum, Park Street, Kolkata",
                    "latitude": 22.5576,
                    "longitude": 88.3500,
                    "estimatedCost": 200,
                    "reason": "Indoor cultural alternative"
                },
                {
                    "id": "swap_rec_2",
                    "name": "St. Paul's Cathedral",
                    "description": "Pristine Gothic cathedral with serene gardens and historic colonial stained glass.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "10:30 AM",
                    "durationMinutes": 90,
                    "locationName": "St. Paul's Cathedral, Cathedral Road, Kolkata",
                    "latitude": 22.5447,
                    "longitude": 88.3470,
                    "estimatedCost": 0,
                    "reason": "Heritage architecture"
                },
                {
                    "id": "swap_rec_3",
                    "name": "Birla Planetarium",
                    "description": "Iconic single-story dome planetarium offering immersive astronomy shows.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "11:00 AM",
                    "durationMinutes": 90,
                    "locationName": "Birla Planetarium, Jawaharlal Nehru Rd, Kolkata",
                    "latitude": 22.5458,
                    "longitude": 88.3473,
                    "estimatedCost": 150,
                    "reason": "Science & astronomy"
                }
            ]
        elif is_goa:
            return [
                {
                    "id": "swap_rec_1",
                    "name": "Fort Aguada & 17th Century Lighthouse",
                    "description": "Historic Portuguese fortress with expansive views of the Arabian Sea.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "10:00 AM",
                    "durationMinutes": 120,
                    "locationName": "Fort Aguada, Candolim, Goa",
                    "latitude": 15.4920,
                    "longitude": 73.7737,
                    "estimatedCost": 300,
                    "reason": "Coastal fortress view"
                },
                {
                    "id": "swap_rec_2",
                    "name": "Fontainhas Latin Quarter Walk",
                    "description": "Stroll past vibrant colorful Portuguese villas, art cafes, and narrow heritage lanes.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "10:30 AM",
                    "durationMinutes": 90,
                    "locationName": "Fontainhas Latin Quarter, Panaji, Goa",
                    "latitude": 15.4960,
                    "longitude": 73.8300,
                    "estimatedCost": 200,
                    "reason": "Heritage walking tour"
                },
                {
                    "id": "swap_rec_3",
                    "name": "Chapora Fort Sunset Promenade",
                    "description": "Scenic hilltop fort ruins offering panoramic coastline and river mouth views.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "04:30 PM",
                    "durationMinutes": 90,
                    "locationName": "Chapora Fort, Vagator, Goa",
                    "latitude": 15.6056,
                    "longitude": 73.7371,
                    "estimatedCost": 0,
                    "reason": "Scenic hilltop sunset"
                }
            ]
        else:
            base_lat = current_activity.get("latitude") or (trip_context.get("destination") or {}).get("latitude") or 0.0
            base_lng = current_activity.get("longitude") or (trip_context.get("destination") or {}).get("longitude") or 0.0
            return [
                {
                    "id": "swap_rec_1",
                    "name": f"{dest_name} Central Cultural Museum",
                    "description": f"Heritage exhibition showcasing regional history, art, and cultural artifacts in {dest_name}.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "10:00 AM",
                    "durationMinutes": 120,
                    "locationName": f"Central Museum, {dest_name}",
                    "latitude": base_lat,
                    "longitude": base_lng,
                    "estimatedCost": 200,
                    "reason": "Indoor cultural alternative"
                },
                {
                    "id": "swap_rec_2",
                    "name": f"{dest_name} Royal Botanical Promenade",
                    "description": f"Pristine green gardens with heritage flora, fountains, and peaceful shaded walking trails.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "10:30 AM",
                    "durationMinutes": 90,
                    "locationName": f"Botanical Promenade, {dest_name}",
                    "latitude": base_lat + 0.005 if base_lat else None,
                    "longitude": base_lng + 0.005 if base_lng else None,
                    "estimatedCost": 100,
                    "reason": "Nature & relaxation"
                },
                {
                    "id": "swap_rec_3",
                    "name": f"{dest_name} Artisanal Heritage Market",
                    "description": f"Vibrant traditional craft quarter featuring handmade art, local spices, and street tea stalls.",
                    "date": current_activity.get("date", "2026-10-15"),
                    "startTime": "11:00 AM",
                    "durationMinutes": 90,
                    "locationName": f"Artisanal Quarter, {dest_name}",
                    "latitude": base_lat - 0.004 if base_lat else None,
                    "longitude": base_lng - 0.004 if base_lng else None,
                    "estimatedCost": 0,
                    "reason": "Local heritage shopping"
                }
            ]

    def generate_chat_response(self, messages: List[Dict[str, str]], trip_context: Dict[str, Any]) -> Dict[str, Any]:
        dest_name = (trip_context.get("destination") or {}).get("name") or "your destination"
        last_user_msg = ""
        for m in reversed(messages or []):
            if _extract_msg_attr(m, "role") == "user":
                last_user_msg = _extract_msg_attr(m, "text")
                break

        q = last_user_msg.lower()
        if "food" in q or "eat" in q or "restaurant" in q or "dine" in q:
            return {
                "reply": f"Here are the top-rated local dining spots in {dest_name}: try regional thalis, seafood shacks, or historic colonial cafes near your stay.",
                "actionType": "food",
                "actionPayload": f"Top Dining in {dest_name}"
            }
        elif "cab" in q or "ride" in q or "transport" in q or "drive" in q:
            return {
                "reply": f"Chauffeur cabs and local rides are readily available in {dest_name}. You can pre-book transfers directly in VoyageAI.",
                "actionType": "cab",
                "actionPayload": dest_name
            }
        elif "map" in q or "nearby" in q or "place" in q:
            return {
                "reply": f"I've highlighted your location and scheduled itinerary spots on the VoyageAI map for {dest_name}.",
                "actionType": "map",
                "actionPayload": dest_name
            }
        elif "spent" in q or "budget" in q or "cost" in q:
            return {
                "reply": f"Your current trip budget for {dest_name} is managed in the Expense Ledger. Tap below to review real-time spending.",
                "actionType": "expense",
                "actionPayload": "Ledger"
            }
        else:
            return {
                "reply": f"I'm your VoyageAI Copilot for {dest_name}. Based on your scheduled itinerary, how would you like to refine your trip today?",
                "actionType": None,
                "actionPayload": None
            }

    def generate_day_optimization(self, day_info: Dict[str, Any], activities: List[Dict[str, Any]], goal: str) -> List[Dict[str, Any]]:
        # Sort activities chronologically by time slot and assign clean standard time slots
        slots = ["09:30 AM", "01:00 PM", "04:30 PM", "07:30 PM"]
        sorted_acts = sorted(activities, key=lambda a: (a.get("latitude") or 0) + (a.get("longitude") or 0))
        optimized = []
        for idx, act in enumerate(sorted_acts):
            updated = dict(act)
            updated["timeSlot"] = slots[idx % len(slots)]
            optimized.append(updated)
        return optimized

    def generate_budget_rebalance(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Deterministic candidates for AI_PROVIDER=mock and tests: a cheaper walk for a CUT (the priciest stops
        first; a stop over ₹300 is replaced, the others dropped), a pricier stop for an UPGRADE."""
        direction = context.get("direction")
        acts = sorted(context.get("activities") or [], key=lambda a: -(a.get("cost") or 0))
        out = []
        for n, act in enumerate(acts, 1):
            cost = int(act.get("cost") or 0)
            place = act.get("locationName") or act.get("title") or "City Center"
            opts = act.get("options")
            if opts is not None:      # opening hours on: only a listed open place, never an invented one
                if direction == "CUT" and cost > 0:
                    if cost > 300 and opts:
                        out.append({"activityId": act["id"], "kind": "REPLACE",
                                    "replacement": {"placeRef": opts[0]["ref"], "name": opts[0]["name"],
                                                    "description": "Open at this time and cheaper.",
                                                    "locationName": opts[0]["name"], "estimatedCost": max(0, cost // 4)},
                                    "reason": "Open at this time, at a fraction of the cost."})
                    else:
                        out.append({"activityId": act["id"], "kind": "REMOVE", "reason": "A paid stop that can be skipped."})
                elif direction == "UPGRADE" and opts:
                    out.append({"activityId": act["id"], "kind": "REPLACE",
                                "replacement": {"placeRef": opts[0]["ref"], "name": opts[0]["name"],
                                                "description": "A better-rated place open at this time.",
                                                "locationName": opts[0]["name"], "estimatedCost": cost + max(100, cost // 2)},
                                "reason": "A better-rated place, open at this time."})
                continue
            if direction == "CUT" and cost > 0:
                if cost > 300:
                    out.append({"activityId": act["id"], "kind": "REPLACE",
                                "replacement": {"name": f"Old Town Heritage Walk {n}",
                                                "description": "Guided walk through the local markets and old streets.",
                                                "locationName": place, "latitude": act.get("latitude"), "longitude": act.get("longitude"),
                                "estimatedCost": max(0, cost // 4)},
                                "reason": "Keeps the area and the time slot, at a fraction of the cost."})
                else:
                    out.append({"activityId": act["id"], "kind": "REMOVE", "reason": "A small paid stop that can be skipped."})
            elif direction == "UPGRADE":
                out.append({"activityId": act["id"], "kind": "REPLACE",
                            "replacement": {"name": f"Premium Local Experience {n}",
                                            "description": "A guided, higher-end version of this stop.",
                                            "locationName": place, "latitude": act.get("latitude"), "longitude": act.get("longitude"),
                                            "estimatedCost": cost + max(100, cost // 2)},
                            "reason": "A better-rated experience in the same area."})
        return {"candidates": out}

    def generate_weather_replan(self, forecast: Dict[str, Any], activities: List[Dict[str, Any]]) -> Dict[str, Any]:
        recs = []
        for act in activities:
            title_lower = (act.get("title") or "").lower()
            if any(kw in title_lower for kw in ["beach", "fort", "promenade", "outdoor", "cruise", "market"]):
                recs.append({
                    "action": "REPLACE_ACTIVITY",
                    "activityId": act.get("id"),
                    "activityTitle": act.get("title"),
                    "weatherAlert": forecast.get("condition", "Heavy Monsoon Rain"),
                    "replacement": {
                        "name": f"Indoor Cultural Museum & Art Gallery Visit",
                        "description": "Explore covered historical galleries, art exhibits, and indoor artisan cafes.",
                        "timeSlot": act.get("timeSlot", "02:00 PM"),
                        "locationName": f"Central Cultural Museum, {act.get('locationName', 'City')}",
                        "latitude": act.get("latitude", 15.5),
                        "longitude": act.get("longitude", 73.8),
                        "estimatedCost": 250
                    },
                    "reason": "Avoids heavy rain during outdoor period"
                })
                if len(recs) >= 2:
                    break

        return {
            "weatherAlert": forecast,
            "recommendations": recs
        }

    def generate_refinement_actions(self, instruction: str, current_itinerary: Dict[str, Any]) -> List[Dict[str, Any]]:
        actions = []
        days = current_itinerary.get("days", [])
        for day in days:
            for act in day.get("activities", []):
                if act.get("estimatedCostInr", 0) > 700:
                    actions.append({
                        "type": "REPLACE_ACTIVITY",
                        "dayId": day.get("id"),
                        "activityId": act.get("id"),
                        "activityTitle": act.get("title"),
                        "replacement": {
                            "name": f"Relaxed Local Promenade & Artisanal Tea Stalls",
                            "description": "Scenery stroll and traditional tea tasting experience.",
                            "timeSlot": act.get("timeSlot", "04:00 PM"),
                            "locationName": act.get("locationName", "City Promenade"),
                            "latitude": act.get("latitude", 15.5),
                            "longitude": act.get("longitude", 73.8),
                            "estimatedCost": 150
                        },
                        "reason": f"Refined based on user instruction: '{instruction}'"
                    })
                    return actions
        return actions

# ---------------------------------------------------------
# Vertex AI Integration Setup (matching template)
# ---------------------------------------------------------
class GeminiProvider(AIProviderInterface):
    """
    Google Gemini API Provider for Itinerary Generation & Assistant tools.
    Uses centralized HTTP execution with automatic JSON fence stripping.
    """
    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key
        self.model_name = model_name

    def _get_api_key(self) -> str:
        key = self.api_key or os.getenv("GEMINI_API_KEY")
        if not key or not key.strip():
            logger.error("[AI_CONFIG_ERROR] GEMINI_API_KEY is missing or empty.")
            raise ValueError("AI_CONFIG_ERROR: GEMINI_API_KEY is missing or empty.")
        return key.strip()

    def _execute_gemini_request(self, prompt: str, temperature: float = 0.2, timeout: int = 25) -> str:
        """Centralized executor handling network calls, status logging, and JSON extraction with multi-model fallback."""
        api_key = self._get_api_key()
        resolved_primary = _resolve_model_name(self.model_name)
        
        # Ordered list of high-availability models with verified low latency & zero 503 errors
        candidate_models = [
            resolved_primary,
            "gemini-3.5-flash-lite",
            "gemini-flash-lite-latest",
            "gemini-3.8-flash",
            "gemini-3.7-flash",
        ]
        # De-duplicate while preserving order
        candidate_models = list(dict.fromkeys(candidate_models))

        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": temperature
            }
        }

        last_error = None

        for model_name in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            for attempt in range(1, 3):
                try:
                    response = requests.post(url, json=payload, headers=headers, timeout=timeout)

                    if response.status_code == 200:
                        res_json = response.json()
                        candidates = res_json.get("candidates", [])
                        if not candidates:
                            continue

                        parts = candidates[0].get("content", {}).get("parts", [])
                        if not parts or "text" not in parts[0]:
                            continue

                        raw_text = parts[0]["text"].strip()
                        if raw_text.startswith("```"):
                            raw_text = re.sub(r"^```(?:json)?\n?", "", raw_text, flags=re.IGNORECASE)
                            raw_text = re.sub(r"\n?```$", "", raw_text)
                        
                        logger.info(f"[GEMINI SUCCESS] Model '{model_name}' successfully generated response")
                        return raw_text

                    logger.warning(f"[GEMINI HTTP {response.status_code}] Model '{model_name}' (Attempt {attempt}): {response.text[:120]}")

                    if response.status_code in (401, 403):
                        raise RuntimeError(f"AI_AUTH_ERROR: Invalid API Key (HTTP {response.status_code})")
                    
                    # If 503 (high demand), 429 (rate limit), or 404, break attempt loop to switch to next model immediately
                    if response.status_code in (404, 429, 500, 502, 503, 504):
                        last_error = f"Model {model_name} HTTP {response.status_code}"
                        break

                except requests.exceptions.Timeout:
                    last_error = f"Model {model_name} timeout"
                    if attempt < 2:
                        time.sleep(1.0)
                        continue
                    break
                except Exception as exc:
                    last_error = str(exc)
                    break

        raise RuntimeError(f"AI_GENERATION_ERROR: All Gemini candidate models failed. Last error: {last_error}")

    def generate_swap_recommendations(self, current_activity: Dict[str, Any], trip_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        dest_name = (trip_context.get("destination") or {}).get("name") or "India"
        prompt = f"""You are an expert travel concierge for VoyageAI. Provide 3 high-quality, realistic alternative activities to replace a specific item in a traveler's itinerary.

LOCATION & TRIP CONTEXT:
- Destination: {dest_name}
- Current Trip Budget: {trip_context.get('budgetLevel', 'MODERATE')}
- For dining alternatives, respect the trip diet: {trip_context.get('diet', 'MIXED')}.

ACTIVITY TO REPLACE:
- Name: {current_activity.get('title')}
- Slot: {current_activity.get('timeSlot')} (Date: {current_activity.get('date', 'N/A')})
- Location: {current_activity.get('locationName')}
- Est. Cost: ₹{current_activity.get('estimatedCostInr', 0)}
- Description: {current_activity.get('description')}

REQUIREMENTS:
1. Provide EXACTLY 3 distinct alternatives that fit the time slot "{current_activity.get('timeSlot')}".
2. Diversify options:
   - Option 1: Similar vibe/category in the same district.
   - Option 2: Lower-cost or culturally distinct alternative.
   - Option 3: Relaxed or experiential alternative.
3. Do NOT recommend the venue being replaced.
4. Keep durations realistic (60 to 180 minutes).

Output ONLY a valid JSON object matching this schema:
{{
  "recommendations": [
    {{
      "id": "swap-1",
      "name": "Distinct Alternative Name",
      "description": "Concise summary of what makes this experience worthwhile.",
      "date": "{current_activity.get('date', '2026-10-15')}",
      "startTime": "{current_activity.get('timeSlot', '10:00 AM')}",
      "durationMinutes": 90,
      "locationName": "Precise Establishment Name, Neighborhood",
      "latitude": {float(current_activity.get('latitude') or 0.0)},
      "longitude": {float(current_activity.get('longitude') or 0.0)},
      "estimatedCost": 300,
      "reason": "Direct explanation of why this replaces the original activity effectively."
    }}
  ]
}}
"""
        try:
            raw_text = self._execute_gemini_request(prompt, temperature=0.3, timeout=12)
            data = json.loads(raw_text)
            recs = data.get("recommendations")
            if isinstance(recs, list) and len(recs) > 0:
                return recs
        except Exception as e:
            logger.warning(f"[SWAP RECS WARN] Live Gemini call failed: {e}.")
        raise RuntimeError("AI_GENERATION_ERROR: Gemini did not return a usable generate_swap_recommendations result")

    def generate_chat_response(self, messages: List[Dict[str, str]], trip_context: Dict[str, Any]) -> Dict[str, Any]:
        dest_name = (trip_context.get("destination") or {}).get("name") or "India"
        formatted_messages = "\n".join([f"{_extract_msg_attr(m, 'role', 'user').upper()}: {_extract_msg_attr(m, 'text', '')}" for m in (messages or [])[-6:]])

        nearby_str = ""
        if trip_context.get("nearbyPlaces"):
            nearby_str = f"\n- User Physical Location & Real Nearby Spots: {json.dumps(trip_context.get('nearbyPlaces'))}"

        prompt = f"""You are VoyageAI's in-trip AI Concierge. Deliver direct, contextual, and accurate travel assistance for {dest_name}, India.

TRIP PROFILE:
- Target Destination: {dest_name}
- Duration: {trip_context.get('totalDays', 4)} Days | Budget: {trip_context.get('budgetLevel', 'MODERATE')}
- Dining preference: {trip_context.get("diet", "MIXED")}. Respect it for meals and avoid unverifiable menu claims.
- Current Itinerary Context: {json.dumps(trip_context.get('currentItinerarySummary', 'Not provided'))}{nearby_str}

CONVERSATION HISTORY:
{formatted_messages}

OPERATING GUIDELINES:
1. Be warm, hyper-local, and practical. Keep responses under 3-4 sentences unless detailed recommendations are explicitly requested.
2. If suggesting dining or locations, prioritize places physically near the active itinerary stops or current POIs.
3. ACTION ROUTING:
   - Set `actionType: "food"` if user asks for dining, cafes, bars, or food spots.
   - Set `actionType: "cab"` if user asks to travel, hail a cab, or navigate between locations.
   - Set `actionType: "map"` if user asks where a place is or asks for directions.
   - Set `actionType: "expense"` if user mentions spending, logging costs, or budgets.
   - Otherwise, set `actionType: null`.
4. Set `actionPayload` to the specific search query or destination string for the UI to consume (or null if none).

Output ONLY valid JSON:
{{
  "reply": "Conversational, accurate response directly answering the traveler.",
  "actionType": "food|cab|map|expense|null",
  "actionPayload": "string or null"
}}
"""
        try:
            raw_text = self._execute_gemini_request(prompt, temperature=0.3, timeout=12)
            data = json.loads(raw_text)
            if isinstance(data, dict) and "reply" in data:
                raw_reply = data["reply"]
                if isinstance(raw_reply, dict):
                    data["reply"] = raw_reply.get("reply") or raw_reply.get("text") or str(raw_reply)
                elif isinstance(raw_reply, str) and raw_reply.strip().startswith("{") and raw_reply.strip().endswith("}"):
                    try:
                        sub_json = json.loads(raw_reply.strip())
                        if isinstance(sub_json, dict) and "reply" in sub_json:
                            data["reply"] = sub_json["reply"]
                    except Exception:
                        pass
                return data
        except Exception as e:
            logger.warning(f"[CHAT WARN] Live Gemini call failed: {e}.")
        raise RuntimeError("AI_GENERATION_ERROR: Gemini did not return a usable generate_chat_response result")

    def generate_day_optimization(self, day_info: Dict[str, Any], activities: List[Dict[str, Any]], goal: str) -> List[Dict[str, Any]]:
        prompt = f"""You are VoyageAI's Route Optimization Engine. Reorder and balance activities for Day {day_info.get('dayNumber', 1)} to achieve: "{goal}".

CURRENT ACTIVITIES ON SCHEDULE:
{json.dumps(activities, indent=2)}

RULES:
1. PRESERVE IDs: Every input `id` must be returned in `optimizedActivities` with its original value unchanged. Do NOT invent new IDs or drop existing ones.
2. GEOGRAPHIC SEQUENCING: Reorder stops to minimize transit distance and eliminate geographic backtracking.
3. TIME ALLOCATION: Reassign `timeSlot` sequentially (format: "hh:mm AM/PM"), allowing reasonable transit and dwell buffers between stops.

Output ONLY valid JSON:
{{
  "optimizedActivities": [
    {{
      "id": "original_id_preserved",
      "timeSlot": "09:30 AM",
      "title": "Activity Name",
      "locationName": "Location Name",
      "latitude": 15.54,
      "longitude": 73.75
    }}
  ]
}}
"""
        try:
            raw_text = self._execute_gemini_request(prompt, temperature=0.2, timeout=15)
            data = json.loads(raw_text)
            opt = data.get("optimizedActivities")
            if isinstance(opt, list) and len(opt) > 0:
                act_map = {a["id"]: a for a in activities if "id" in a}
                result = []
                for item in opt:
                    orig = act_map.get(item.get("id"))
                    if orig:
                        merged = dict(orig)
                        if item.get("timeSlot"):
                            merged["timeSlot"] = item["timeSlot"]
                        result.append(merged)
                if len(result) == len(activities):
                    return result
        except Exception as e:
            logger.warning(f"[DAY OPTIMIZATION WARN] Live Gemini call failed: {e}.")
        raise RuntimeError("AI_GENERATION_ERROR: Gemini did not return a usable generate_day_optimization result")

    def generate_budget_rebalance(self, context: Dict[str, Any]) -> Dict[str, Any]:
        direction = context.get("direction")
        gap = int(context.get("gap") or 0)
        if direction == "CUT":
            goal = (f"The plan costs ₹{gap:,} more than the budget. Propose as many changes as it takes to save MORE than "
                    f"₹{gap:,} in total (extra candidates are fine: the server picks the best set).\n"
                    "- REPLACE: a cheaper real place of the same kind, in the same area and time slot.\n"
                    "- REMOVE: drop a paid stop. Use removals freely whenever cheaper swaps alone can't close the gap.\n"
                    "Every replacement must cost LESS than the activity it replaces.")
        else:
            goal = (f"The budget is ₹{gap:,} above what the plan costs. Propose upgrades that together add up to AT MOST ₹{gap:,}. "
                    "Do not exceed it: the server drops what does not fit.\n"
                    "- REPLACE only, never REMOVE: a better-rated or more memorable real place of the same kind, in the same "
                    "area and time slot, matching the travel style.\n"
                    "Every replacement must cost MORE than the activity it replaces, and the extra for each must be at most "
                    f"₹{gap:,}.")
        hours_rule = ("\n4. OPENING HOURS: each activity lists `options`: the only places open at its date and time. A "
                      "replacement MUST be one of that activity's options: copy its `ref` into `placeRef` and its `name` "
                      "into `name`. An activity with no options can only be removed (CUT) or left as it is."
                      if context.get("hoursChecked") else "")
        ref_field = '"placeRef": "P1a2b3c4", ' if context.get("hoursChecked") else ""
        prompt = f"""You are VoyageAI's trip budget planner. A traveller changed their trip's budget. Adjust an already-planned itinerary by replacing or removing activities. You never add activities, move days, or change dates.

TRIP: {context.get('destination') or 'the destination'} | travellers: {context.get('travelers') or 1} | travel style: {context.get('travelStyle') or 'any'} | purpose: {context.get('purpose') or 'leisure'}
All costs are in rupees (INR) for the whole group.
Budget: ₹{int(context.get('newBudget') or 0):,}. Planned activity cost now: ₹{int(context.get('planned') or 0):,}.{f" Travel there and back (fixed, not yours to change): ₹{int(context['travel']):,}." if context.get('travel') else ""}{f" Kept for stays and everyday meals: ₹{int(context['reserve']):,}." if context.get('reserve') else ""}

GOAL:
{goal}

CHANGEABLE ACTIVITIES (id, day, time, title, place, cost):
{json.dumps(context.get('activities') or [], ensure_ascii=False)}

RULES:
1. Only use activity ids from the list above.
2. A replacement must be a real, named, specific place or experience that exists in or near {context.get('destination') or 'the destination'}. Never a generic name such as "local restaurant" or "city walk". Do not repeat a place that is already in the itinerary.
3. Keep the replacement near the original (same area). Give a realistic total cost in rupees for the group, and the place's approximate latitude and longitude.{hours_rule}

Output ONLY valid JSON:
{{"candidates": [
  {{"activityId": "id from the list", "kind": "REPLACE", "replacement": {{{ref_field}"name": "Specific Place Name", "description": "One sentence on what it is.", "locationName": "Specific Place Name", "latitude": 15.54, "longitude": 73.75, "estimatedCost": 300}}, "reason": "One short sentence."}},
  {{"activityId": "id from the list", "kind": "REMOVE", "reason": "One short sentence."}}
]}}
"""
        try:
            raw_text = self._execute_gemini_request(prompt, temperature=0.2, timeout=25)
            data = json.loads(raw_text)
            if isinstance(data, dict) and isinstance(data.get("candidates"), list):
                return data
        except Exception as e:
            logger.warning(f"[BUDGET REBALANCE WARN] Live call failed: {type(e).__name__}")
        raise RuntimeError("AI_GENERATION_ERROR: no usable generate_budget_rebalance result")

    def generate_weather_replan(self, forecast: Dict[str, Any], activities: List[Dict[str, Any]]) -> Dict[str, Any]:
        prompt = f"""You are VoyageAI's Dynamic Weather Re-planning Assistant.
Audit the scheduled activities against the weather forecast. Identify exposed outdoor activities at risk from severe weather and propose verified indoor or sheltered alternatives.

WEATHER ADVISORY:
{json.dumps(forecast)}

CURRENT ACTIVITIES:
{json.dumps(activities, indent=2)}

INSTRUCTIONS:
1. Flag ONLY outdoor activities whose `date` is in `badWeatherDates` and that the forecast for that day genuinely compromises.
2. Provide an indoor alternative in the same general neighborhood matching the original time slot.
3. Retain exact `activityId` from the input for tracking.

Output ONLY valid JSON:
{{
  "weatherAlert": {json.dumps(forecast)},
  "recommendations": [
    {{
      "action": "REPLACE_ACTIVITY",
      "activityId": "original_activity_id",
      "activityTitle": "Original Outdoor Activity Title",
      "weatherAlert": "{forecast.get('condition', 'Adverse Weather')}",
      "replacement": {{
        "name": "Indoor Alternative Title",
        "description": "Short explanation of the indoor experience.",
        "timeSlot": "Preserved timeSlot",
        "locationName": "Specific Indoor Location, City",
        "latitude": 15.5,
        "longitude": 73.8,
        "estimatedCost": 250
      }},
      "reason": "Why this indoor alternative is safe and enjoyable under current conditions."
    }}
  ]
}}
"""
        try:
            raw_text = self._execute_gemini_request(prompt, temperature=0.2, timeout=15)
            data = json.loads(raw_text)
            if "recommendations" in data:
                return data
        except Exception as e:
            logger.warning(f"[WEATHER REPLAN WARN] Live Gemini call failed: {e}.")
        raise RuntimeError("AI_GENERATION_ERROR: Gemini did not return a usable generate_weather_replan result")

    def generate_refinement_actions(self, instruction: str, current_itinerary: Dict[str, Any]) -> List[Dict[str, Any]]:
        prompt = f"""You are VoyageAI's conversational itinerary editing engine.
Translate the user's natural language instruction into precise structured modification actions.

USER INSTRUCTION: "{instruction}"
CURRENT ITINERARY SUMMARY:
{json.dumps(current_itinerary, indent=2)}

INSTRUCTION:
Generate structured actions to execute. Return ONLY valid JSON matching this schema:
{{
  "actions": [
    {{
      "type": "REPLACE_ACTIVITY",
      "dayId": "day_id_if_known",
      "activityId": "activity_id_to_modify",
      "activityTitle": "Original Activity Title",
      "replacement": {{
        "name": "New Replacement Activity Title",
        "description": "Short description",
        "timeSlot": "10:00 AM",
        "locationName": "Specific Place Name",
        "latitude": 15.54,
        "longitude": 73.75,
        "estimatedCost": 200
      }},
      "reason": "Why this action fulfills user instruction"
    }}
  ]
}}
"""
        try:
            raw_text = self._execute_gemini_request(prompt, temperature=0.2, timeout=15)
            data = json.loads(raw_text)
            acts = data.get("actions")
            if isinstance(acts, list):
                return acts
        except Exception as e:
            logger.warning(f"[REFINEMENT WARN] Live Gemini call failed: {e}.")
        raise RuntimeError("AI_GENERATION_ERROR: Gemini did not return a usable generate_refinement_actions result")


class OpenAIProvider(GeminiProvider):
    """
    Same prompts and parsing as GeminiProvider; only the model call goes to OpenAI
    (OPENAI_MODEL, default gpt-4.1-mini) in JSON mode.
    """
    def _execute_gemini_request(self, prompt: str, temperature: float = 0.2, timeout: int = 25) -> str:
        from openai_client import chat_json
        raw_text = chat_json(prompt, temperature=temperature, timeout=max(timeout, 30))
        return _strip_fences(raw_text)

def _strip_fences(raw_text: str) -> str:
    if raw_text.startswith("```"):
        raw_text = re.sub(r"^```(?:json)?\n?", "", raw_text, flags=re.IGNORECASE)
        raw_text = re.sub(r"\n?```$", "", raw_text)
    return raw_text


class FallbackAIProvider:
    """
    Tries each provider in order and returns the first success.
    Used for AI_PROVIDER=openai: OpenAI first, Gemini as the backup when OpenAI fails
    or hits its rate limit. Never falls back to mock data.
    """
    def __init__(self, providers: List[AIProviderInterface]):
        self.providers = providers

    def __getattr__(self, name: str):
        def call(*args, **kwargs):
            last_error: Optional[Exception] = None
            for provider in self.providers:
                try:
                    return getattr(provider, name)(*args, **kwargs)
                except Exception as err:
                    last_error = err
                    logger.warning(f"[AI FALLBACK] {provider.__class__.__name__}.{name} failed: {err}")
            raise RuntimeError(f"AI_GENERATION_ERROR: all providers failed ({last_error})")
        return call


def ai_provider_name() -> str:
    """The configured provider setting: openai (default), gemini or mock."""
    return os.getenv("AI_PROVIDER", "openai").lower().strip()


def get_ai_provider():
    provider_type = ai_provider_name()
    if provider_type == "mock":
        return MockAIProvider()
    if provider_type == "gemini":
        return GeminiProvider()
    return FallbackAIProvider([OpenAIProvider(), GeminiProvider()])


def complete_json(prompt: str, temperature: float = 0.3, timeout: int = 25) -> str:
    """
    One JSON-mode completion through the configured provider chain
    (OpenAI, then Gemini as backup). For call sites that build their own prompt.
    Raises RuntimeError if every provider fails, and in mock mode.
    """
    provider_type = ai_provider_name()
    if provider_type == "mock":
        raise RuntimeError("AI_PROVIDER=mock: no live completion available")
    chain = [GeminiProvider()] if provider_type == "gemini" else [OpenAIProvider(), GeminiProvider()]
    last_error: Optional[Exception] = None
    for provider in chain:
        try:
            return provider._execute_gemini_request(prompt, temperature=temperature, timeout=timeout)
        except Exception as err:
            last_error = err
            logger.warning(f"[AI FALLBACK] {provider.__class__.__name__} completion failed: {err}")
    raise RuntimeError(f"AI_GENERATION_ERROR: all providers failed ({last_error})")


class DynamicAIProviderProxy:
    """
    Routes every call to the provider named by AI_PROVIDER at call time.
    Errors from the real provider are raised, never replaced with mock data:
    mock output looks real to users and must only appear when AI_PROVIDER=mock.
    """
    def __getattr__(self, name: str):
        return getattr(get_ai_provider(), name)


ai_provider_service = DynamicAIProviderProxy()



