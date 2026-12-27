"""AI concierge: POST /api/ai/concierge.

Mounted in main.py. Shared dependencies are in deps.py."""

from fastapi import APIRouter, HTTPException, Depends
from typing import Callable, Optional, List, Dict, Any
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import AuthUser
from models_itinerary import ItineraryModel, ItineraryDayModel, ItineraryActivityModel
from restaurant_ranking import rank_food_slots, resolve_diet
from ownership import find_owned_trip, find_owned_activity
from billing import limits
import open_places
from deps import log_frontend_payload, open_swap_options, print_json_pretty


def log_pipeline_5_steps(
    flow_name: str,
    user_sends: Any,
    backend_received: Any,
    given_to_ai: Any,
    ai_returned: Any,
    send_to_frontend: Any
):
    """
    Prints the complete execution flow in the EXACT 5-step order requested:
    1. WHAT USER SENDS
    2. WHAT BACKEND RECEIVED
    3. WHAT BACKEND IS GIVING TO AI
    4. WHAT AI HAS RETURNED
    5. WHAT YOU WILL SEND TO FRONTEND
    """
    border = "=" * 80
    sub_border = "-" * 80

    print(f"\n{border}", flush=True)
    print(f"🚀 [5-STEP PIPELINE LOG] Flow: {flow_name}", flush=True)
    print(f"{border}", flush=True)

    print("\n1️⃣  WHAT USER SENDS (Frontend Request Payload):", flush=True)
    print(sub_border, flush=True)
    print(print_json_pretty(user_sends), flush=True)

    print("\n2️⃣  WHAT BACKEND RECEIVED (Parsed & Extracted Payload):", flush=True)
    print(sub_border, flush=True)
    print(print_json_pretty(backend_received), flush=True)

    print("\n3️⃣  WHAT BACKEND IS GIVING TO AI (Constructed Prompt & Context):", flush=True)
    print(sub_border, flush=True)
    if isinstance(given_to_ai, dict) and "prompt" in given_to_ai:
        print("🔹 AI Input Context Data:", flush=True)
        print(print_json_pretty(given_to_ai.get("input_data", {})), flush=True)
        print("\n🔹 Constructed Prompt Sent To Model:", flush=True)
        print(given_to_ai.get("prompt"), flush=True)
    else:
        print(print_json_pretty(given_to_ai), flush=True)

    print("\n4️⃣  WHAT AI HAS RETURNED (Raw Model Output):", flush=True)
    print(sub_border, flush=True)
    print(print_json_pretty(ai_returned), flush=True)

    print("\n5️⃣  WHAT YOU WILL SEND TO FRONTEND (Final Response Sent Back to UI):", flush=True)
    print(sub_border, flush=True)
    print(print_json_pretty(send_to_frontend), flush=True)

    print(f"\n{border}\n", flush=True)


# ── AI CONCIERGE HTTP FALLBACK ENDPOINT ──

class ConciergeRequest(BaseModel):
    message: Optional[str] = None
    query: Optional[str] = None
    intent: Optional[str] = "CHAT"
    mode: Optional[str] = "local"
    tripId: Optional[str] = None
    trip_id: Optional[str] = None
    activityId: Optional[str] = None
    activity_id: Optional[str] = None
    dayId: Optional[str] = None
    day_id: Optional[str] = None
    itineraryId: Optional[str] = None
    itinerary_id: Optional[str] = None
    userId: Optional[str] = None
    user_id: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    context: Optional[Dict[str, Any]] = None
    tripContext: Optional[Dict[str, Any]] = None
    trip_context: Optional[Dict[str, Any]] = None
    messages: Optional[List[Dict[str, Any]]] = None

    class Config:
        extra = "allow"
        populate_by_name = True


def build_ai_router(get_current_user: Callable[..., AuthUser]) -> APIRouter:
    router = APIRouter()

    @router.post("/api/ai/concierge")
    def ai_concierge(
        req: ConciergeRequest,
        current_user: AuthUser = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        user_msg = req.message or req.query or ""
        if not user_msg or not user_msg.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty.")
        req.message = user_msg
        limits.chat_message_gate(db, current_user.id)

        effective_user_id = current_user.id
        user_email_log = getattr(current_user, "email", None) or f"user:{effective_user_id}"

        log_frontend_payload(
            endpoint="POST /api/ai/concierge",
            payload=req,
            user_email=user_email_log,
            usage_summary={
                "message": "User query string sent from AI Concierge drawer.",
                "intent": f"Query intent ({req.intent}). Routes query to chat, swap, or search pipeline.",
                "tripId / dayId": "Context identifiers used to assemble trip context into prompt."
            }
        )

        from ai_provider import ai_provider_service

        effective_trip_id = req.tripId or req.trip_id
        effective_activity_id = req.activityId or req.activity_id
        effective_day_id = req.dayId or req.day_id
        effective_itinerary_id = req.itineraryId or req.itinerary_id

        # Build context if tripId is present
        trip_context = getattr(req, "tripContext", None) or getattr(req, "trip_context", None) or {}
        itinerary_summary = []
        trip = None
        if effective_trip_id:
            trip = find_owned_trip(db, effective_trip_id, current_user.id)
            if trip:
                destination_info = trip.destination if isinstance(trip.destination, dict) else {"name": str(trip.destination or "India")}
                if not trip_context:
                    trip_context = {
                        "destination": destination_info,
                        "totalDays": trip.total_days,
                        "budgetLevel": (trip.budget or {}).get("level", "MODERATE") if isinstance(trip.budget, dict) else "MODERATE",
                        "startDate": trip.start_date,
                        "endDate": trip.end_date
                    }

                itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip.id).first()
                if itin:
                    effective_itinerary_id = effective_itinerary_id or itin.id
                    days = db.query(ItineraryDayModel).filter(ItineraryDayModel.itinerary_id == itin.id).all()
                    for d in days:
                        acts = db.query(ItineraryActivityModel).filter(ItineraryActivityModel.day_id == d.id).all()
                        itinerary_summary.append({
                            "dayNumber": d.day_number,
                            "date": d.date,
                            "activities": [
                                {
                                    "id": a.id,
                                    "timeSlot": a.time_slot,
                                    "title": a.title,
                                    "estimatedCostInr": a.estimated_cost_inr,
                                    "locationName": a.location_name
                                } for a in acts
                            ]
                        })

        from tour_guide_service import detect_place_intent, process_concierge_message
        dining_intent = detect_place_intent(user_msg)
        if req.intent in (None, "CHAT", "GENERAL_CHAT") and dining_intent and dining_intent["category"] in ("restaurant", "cafe"):
            result = process_concierge_message(
                user_id=current_user.id, message=user_msg, mode="trip" if trip else "local",
                trip_id=trip.id if trip else None, destination_name=destination_info.get("name") if trip else None,
                lat=req.latitude, lng=req.longitude, db=db, device_lat=req.latitude, device_lng=req.longitude,
            )
            return {"type": "chat_response", **result}

        trip_context["diet"] = resolve_diet(current_user.id, effective_trip_id, user_msg, db)
        # Add physical user location POI context if latitude and longitude are supplied
        lat = req.latitude if req.latitude is not None else (req.lat if hasattr(req, "lat") else None)
        lng = req.longitude if req.longitude is not None else (req.lng if hasattr(req, "lng") else None)
        if lat is not None and lng is not None:
            try:
                from tour_guide_service import search_nearby_pois
                nearby = rank_food_slots(search_nearby_pois(float(lat), float(lng), 5000), trip_context["diet"])
                if nearby:
                    trip_context["nearbyPlaces"] = [
                        f"{p['name']} ({p.get('category', 'Place')}, {p.get('distanceMeters', 0)}m away)"
                        for p in nearby[:8]
                    ]
                    trip_context["userLocation"] = {"latitude": float(lat), "longitude": float(lng)}
            except Exception:
                pass

        is_swap_intent = req.intent == "SWAP_ACTIVITY" or "Recommend alternatives for activity:" in req.message or "swap" in req.message.lower()

        if is_swap_intent:
            itin = db.query(ItineraryModel).filter(ItineraryModel.trip_id == trip.id).first() if trip else None
        
            activity = None
            if effective_activity_id:
                owned_act = find_owned_activity(db, effective_activity_id, current_user.id)   # only the user's own activity
                activity = owned_act[0] if owned_act else None

            if open_places.enabled():
                # Opening hours (PLAN.md T4): the same server-built list as the swap modal, never the model's own ideas.
                if activity is None:
                    return {"type": "activity_swap_recommendations", "tripId": effective_trip_id,
                            "activityId": effective_activity_id, "recommendations": [],
                            "reply": "Pick an activity in your plan and I'll suggest places open at that time."}
                owned_trip = owned_act[1]
                day = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == activity.day_id).first()
                opts = open_swap_options(db, activity, owned_trip)
                recommendations = [{
                    "id": o["id"], "name": o["title"], "placeId": o["placeId"], "placeRef": o["placeRef"],
                    "description": o["description"], "date": day.date if day else None, "startTime": activity.time_slot,
                    "durationMinutes": None, "locationName": o["location"], "latitude": o["latitude"],
                    "longitude": o["longitude"], "estimatedCost": o["cost"], "activityType": activity.activity_type,
                    "hours": o["hours"], "reason": f"Open {o['hours']} on that day."} for o in opts["alternatives"]]
                return {
                    "type": "activity_swap_recommendations",
                    "tripId": owned_trip.id,
                    "itineraryId": effective_itinerary_id,
                    "dayId": day.id if day else effective_day_id,
                    "activityId": activity.id,
                    "currentActivity": {"id": activity.id, "title": activity.title, "timeSlot": activity.time_slot,
                                        "locationName": activity.location_name, "date": day.date if day else None},
                    "recommendations": recommendations,
                    "reply": (f"Found {len(recommendations)} places open at {activity.time_slot} for {activity.title}."
                              if recommendations else "Nothing else is open at this time."),
                }

            if activity:
                day = db.query(ItineraryDayModel).filter(ItineraryDayModel.id == activity.day_id).first()
                current_activity_dict = {
                    "id": activity.id,
                    "title": activity.title,
                    "description": activity.description,
                    "timeSlot": activity.time_slot,
                    "locationName": activity.location_name,
                    "latitude": activity.latitude,
                    "longitude": activity.longitude,
                    "estimatedCostInr": activity.estimated_cost_inr,
                    "date": day.date if day else "2026-10-15"
                }
                effective_day_id = effective_day_id or (day.id if day else None)
            else:
                act_name = "Selected Activity"
                if "activity:" in req.message:
                    act_name = req.message.split("activity:")[-1].strip()
                elif "for " in req.message:
                    act_name = req.message.split("for ")[-1].strip()

                dest_obj = trip.destination if trip and isinstance(trip.destination, dict) else {}
                dest_name = dest_obj.get("name") or "Trip Destination"
                dest_lat = dest_obj.get("latitude")
                dest_lng = dest_obj.get("longitude")
                current_activity_dict = {
                    "id": effective_activity_id or "act_temp",
                    "title": act_name,
                    "description": f"Alternative options for {act_name}",
                    "timeSlot": "10:00 AM",
                    "locationName": dest_name,
                    "latitude": dest_lat,
                    "longitude": dest_lng,
                    "estimatedCostInr": 500,
                    "date": "2026-10-15"
                }

            recommendations = ai_provider_service.generate_swap_recommendations(current_activity_dict, trip_context)
            res_payload = {
                "type": "activity_swap_recommendations",
                "tripId": effective_trip_id,
                "itineraryId": effective_itinerary_id or (itin.id if itin else None),
                "dayId": effective_day_id,
                "activityId": effective_activity_id or current_activity_dict["id"],
                "currentActivity": current_activity_dict,
                "recommendations": recommendations,
                "reply": f"Found {len(recommendations)} tailored alternatives for {current_activity_dict['title']}."
            }
            return res_payload

        elif req.intent == "REFINE_ITINERARY":
            actions = ai_provider_service.generate_refinement_actions(req.message, {"context": trip_context, "days": itinerary_summary})
            return {
                "type": "refinement_actions",
                "tripId": effective_trip_id,
                "actions": actions,
                "reply": f"Prepared {len(actions)} optimization action(s) for your itinerary."
            }

        # Default to GENERAL_CHAT / CHAT
        messages_list = []
        if req.messages:
            for m in req.messages:
                r = m.get('role', 'user') if isinstance(m, dict) else (getattr(m, 'role', 'user') or 'user')
                t = m.get('text', '') if isinstance(m, dict) else (getattr(m, 'text', '') or '')
                messages_list.append({"role": str(r), "text": str(t)})
        else:
            messages_list = [{"role": "user", "text": req.message}]
        # Free-form chat goes through the same cost guard as the tour guide chat.
        from cost_guard import evaluate_cost_guards
        should_call_llm, _gate, deflection = evaluate_cost_guards(req.message)
        if not should_call_llm:
            return {
                "type": "chat_response",
                "reply": deflection,
                "actionType": None,
                "actionPayload": None,
            }
        chat_res = ai_provider_service.generate_chat_response(
            messages=messages_list,
            trip_context=trip_context
        )
        if isinstance(chat_res, dict):
            reply_str = chat_res.get("reply") or chat_res.get("text") or "How can I help with your journey?"
            action_type = chat_res.get("actionType")
            action_payload = chat_res.get("actionPayload")
        else:
            reply_str = str(chat_res)
            action_type = None
            action_payload = None

        res_payload = {
            "type": "chat_response",
            "reply": reply_str,
            "actionType": action_type,
            "actionPayload": action_payload
        }

        try:
            log_pipeline_5_steps(
                flow_name="AI Concierge Assistant Chat",
                user_sends=req,
                backend_received={
                    "user": user_email_log,
                    "message": req.message,
                    "intent": req.intent,
                    "tripId": effective_trip_id
                },
                given_to_ai={
                    "input_data": {"userMessage": req.message, "tripContext": trip_context},
                    "prompt": f"User: {req.message} | Context: {trip_context}"
                },
                ai_returned=chat_res,
                send_to_frontend=res_payload
            )
        except Exception:
            pass

        return res_payload

    return router
