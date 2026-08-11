# User Travel Data Storage

The SQLite user database has three authenticated-user tables in addition to `users`.

| Table | Values | Use |
|---|---|---|
| `saved_places` | user ID, TourAPI content ID, creation time | Saved destination list |
| `visited_places` | user ID, TourAPI content ID, visit date, optional note | Visited destination list |
| `search_histories` | user ID, ordered result content ID JSON, creation time | Recent search results |

Each saved or visited destination is unique per user and TourAPI content ID. The travel map
is derived from `visited_places`, so no duplicate map table is created. TourAPI place details,
coordinates, images, source image uploads, OAuth provider tokens, and JWTs are not stored in
these tables.
