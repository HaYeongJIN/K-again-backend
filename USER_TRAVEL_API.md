# User Travel Data API

All endpoints require authentication and operate only on the authenticated user's records.
Android sends `Authorization: Bearer <ACCESS_TOKEN>`; the web client uses the HttpOnly
`kagain_session` cookie. The database stores TourAPI `content_id` references and user-owned
metadata only; clients obtain place details and coordinates through the place API.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/users/me/saved-places` | List saved destinations |
| PUT | `/users/me/saved-places/{content_id}` | Save a destination idempotently |
| DELETE | `/users/me/saved-places/{content_id}` | Remove a saved destination |
| GET | `/users/me/visited-places` | List visited destinations and travel-map source data |
| PUT | `/users/me/visited-places/{content_id}` | Add or update a visited destination |
| DELETE | `/users/me/visited-places/{content_id}` | Remove a visited destination |
| GET | `/users/me/search-histories` | List recent search result sets |
| POST | `/users/me/search-histories` | Record one ordered search result set |
| DELETE | `/users/me/search-histories` | Clear all recent search records |

## Visited place request

```json
{
  "visited_at": "2026-08-11",
  "note": "A short personal memo"
}
```

`visited_at` defaults to the server's current date. `note` is optional and limited to
500 characters.

## Search history request

```json
{
  "result_content_ids": ["126508", "2715601"]
}
```

The list must contain 1 to 10 unique content IDs. Image uploads, OAuth tokens, and JWTs are
never persisted as search history.
