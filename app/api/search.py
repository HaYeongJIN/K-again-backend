from app.models.search_response import SearchResponse

@router.post(
    "/search",
    response_model=SearchResponse
)
async def search_image(file: UploadFile = File(...)):
    image_bytes = await file.read()

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    results = recommend(image)

    for result in results:
        place = fetch_place_detail(result.content_id)

        result.title = place.title
        result.address = place.address
        result.overview = place.overview
        result.image = place.image
        result.homepage = place.homepage
        result.latitude = place.latitude
        result.longitude = place.longitude

    return SearchResponse(
        success=True,
        count=len(results),
        results=results
    )