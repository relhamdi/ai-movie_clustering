from utils.decorators import to_time
from utils.utils_inference import load_inference_data, recommend_movies


@to_time("Inference pipeline")
def main():
    # Data loading
    df_full, df_enriched, model = load_inference_data()

    # movie_ids = [get_random_movie_id(df_full, df_enriched, in_model=False)]
    # print("Random IDs chosen:", movie_ids)
    movie_ids = [
        "157336",    # Interstellar
        "238",      # The Godfather
        "877",      # Scarface
        "629",      # The Usual Suspects
        "13",       # Forrest Gump
        "68718",    # Django Unchained
        "680",      # Pulp Fiction
        "161",      # Ocean's Eleven
        "120",      # The Lord of the Rings: The Fellowship of the Ring
        "489",      # Good Will Hunting
        "56292",    # Mission: Impossible - Ghost Protocol
        "429",      # The Good, the Bad and the Ugly
        "278",      # The Shawshank Redemption
    ]
    recommended_movies = recommend_movies(df_full, model, movie_ids, topn=10)

    print("\n-> Movie recommendations:\n")
    for movie_id in recommended_movies:
        row = df_full[df_full["id"] == movie_id]
        if not row.empty:
            row = row.iloc[0]
            print(
                f"- {row['title']} (ID: {row['id']})",
                f"https://www.imdb.com/fr/title/{row['imdb_id']}",
            )


if __name__ == "__main__":
    main()
