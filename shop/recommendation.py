from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import Product


def recommend_products(product_id, limit=8):

    products = list(
        Product.objects.filter(
            is_active=True
        ).select_related('category')
    )

    if len(products) < 2:
        return []

    product_ids = [
        product.id for product in products
    ]

    if product_id not in product_ids:
        return []

    # Бүтээгдэхүүний мэдээллийг нэгтгэх
    documents = []

    for product in products:

        text = (
            f"{product.name} "
            f"{product.description} "
            f"{product.category.name} "
            f"{product.color}"
        )

        documents.append(text)

    # Текстийг тоон вектор болгох
    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    )

    tfidf_matrix = vectorizer.fit_transform(
        documents
    )

    # Сонгосон бүтээгдэхүүний индекс
    product_index = product_ids.index(
        product_id
    )

    # Төстэй байдлын оноо тооцох
    similarity_scores = cosine_similarity(
        tfidf_matrix[product_index],
        tfidf_matrix
    ).flatten()

    # Оноогоор эрэмбэлэх
    sorted_indices = similarity_scores.argsort()[::-1]

    recommendations = []

    for index in sorted_indices:

        product = products[index]

        # Өөрийг нь санал болгохгүй
        if product.id == product_id:
            continue

        # Ижил төстэй мэдээлэлгүй барааг алгасах
        if similarity_scores[index] <= 0:
            continue

        # Үлдэгдэлгүй бүтээгдэхүүнийг алгасах
        if product.stock == 0:
            continue

        recommendations.append({
            'product_id': product.id,
            'name': product.name,
            'score': round(
                float(similarity_scores[index]), 4
            ),
        })

        if len(recommendations) >= limit:
            break

    return recommendations