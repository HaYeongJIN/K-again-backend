# Search and place contract

The backend owns the Korea Tourism Organization TourAPI key and all TourAPI requests. Android must
call this service only; it must not send a TourAPI key or call the official TourAPI directly.

## `POST /search`

- Request: `multipart/form-data` with optional image field `file` and optional text field `text`.
  At least one field is required. When both are provided, image and text rankings are combined.
- Response: `{ success, count, results }`.
- Each result is ranked and contains `content_id`, `distance`, `title`, `address`,
  `address_detail`, `image`, `overview`, `latitude`, `longitude`, `content_type_id`,
  `telephone`, and `homepage`.

The recommendation service obtains the ranked content IDs from Chroma, then enriches each result
using the same `fetch_place_detail` TourAPI client used by the place endpoint.

## `GET /places/{content_id}`

Returns `{ success, place }`. `place` has camelCase fields: `contentId`, `contentTypeId`, `title`,
`addr1`, `addr2`, `firstImage`, `firstImage2`, `mapX`, `mapY`, `overview`, `tel`, and `homepage`.

Both endpoints may return 502 when TourAPI returns an error, 503 when it cannot be reached, and 404
when a requested content ID is not found.
