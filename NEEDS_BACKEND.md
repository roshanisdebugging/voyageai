# Needs backend

Open items found during the desktop redesign. The screens either hide the problem or can't fix it from the frontend alone.
Line numbers are as of tag `desktop-redesign-v1`.

| # | Item | What happens now | Where | Fix idea |
|---|------|------------------|-------|----------|
| 1 | Archive is not saved | Archiving or cancelling a trip changes only the open page; a reload brings the trip back. | `frontend/src/features/trip/TripContext.tsx:384`, `backend/main.py:2757` | `PATCH /api/trips/{trip_id}` already accepts `status`: limit it to the allowed values, call it from `updateTripStatus`, and add the matching `/ws/app` action. |
| 2 | Trip titles | Every new trip is titled "<Destination> Tour Package". | `backend/trip_lifecycle.py:377` | Use the destination name alone (or a name the user types), and update the stored default titles once. |
| 3 | Explore place IDs repeat | The AI copies the example IDs (`act_1`, `evt_1`), so different places in different cities share an ID. | `backend/trips_service.py:151` (the prompt; `generate_live_destination_highlights`) | Assign IDs on the server after generation, for example a hash of destination and title, including for cached entries. |
| 4 | Add to itinerary reports false success | A failed database write is only logged and the reply still says "success"; the client's `item_id` is used as the primary key, so a repeated ID fails this way. | `backend/main.py:2235` (`add_to_itinerary`, ID at `:2276`) | Always generate the activity ID on the server, and return an error when the commit fails. |
| 5 | Unknown prices stored as 0 | "Price unknown" and "free" can't be told apart. | `backend/models_itinerary.py:39`, `backend/main.py:2263` | Drop the `0` default, store `NULL` when unknown, and keep `0` for known free places (column change goes in `database.init_db()`). |
| 6 | Invented ₹500 | Two fallbacks give an activity a cost of 500 that nobody entered. | `backend/main.py:3401` (Redis itinerary fallback), `backend/main.py:3667` (swap options; also a fixed date) | Send `null` when the cost or date is not known. |
| 7 | No place photos | Place search returns no image, so cards show a placeholder. | `backend/services/google_maps_service.py:668` | Attach images through the same pipeline Explore highlights use (`attach_highlight_images`); Google photos would use extra paid quota. |
| 8 | Email is never verified | Registration marks every email as verified. The badge is hidden until this is real. | `backend/auth.py:125` | Store `False`, set `True` only after a confirmation link, and reset existing accounts. |
| 9 | Stock photo as avatar | Every account is given a stock photo of a stranger. The frontend shows initials instead. | `backend/auth.py:116` | Store no avatar at registration, and clear that URL from existing profiles. |
| 10 | Upgrade has no payment path | "Upgrade Plan" in the message-limit popup only closes it, while the popup promises a Pro plan. | `frontend/src/components/tour-guide/TourGuidePage.tsx:504`, `backend/payment_models.py` (not used by any route) | Build the billing and entitlement routes on those models; until then, say in the popup that Pro isn't available yet. |
