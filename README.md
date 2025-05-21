# AI Movie Recommender

[French README](./README.fr.md)

*The following repo takes part in larger group project about building a movie tracker website with custom recommendations.*

This repo aims to train a movie recommender AI model, based on the [Doc2Vec model](https://radimrehurek.com/gensim/auto_examples/tutorials/run_doc2vec_lee.html). Basically, the model will vectorize a movie description, and then analyze its semantic similarity to other movies, in order to make recommendations.

The model will be trained on [this](https://www.kaggle.com/datasets/alanvourch/tmdb-movies-daily-updates) dataset, cleaned and enriched for better performances.


## Dependencies

- Python 3.10 (untested on other versions)
- Gensim's Doc2Vec (for model training)
- nltk, tqdm and pandas (for data processing)
- requests (for data enrichment)

Dependencies management is done using [uv](https://github.com/astral-sh/uv). You can create the same virtual environment using the following commands in the root directory (after installing `uv`):
```sh
uv venv --python 3.10
.venv/Scripts/activate              # Windows
source .venv/Scripts/activate       # Linux / MacOS
uv pip install -r pyproject.toml
```

> Note: If not already installed, you can also download Python 3.10 using `uv` with the following command:

```sh
uv python install 3.10
```


## Config

### 1. .env file

This project uses a .env file to centralize project variables. If you plan on retraining the model, or enriching the dataset, you can change the *hyperparameters* and *training config* variables, and add one or more [OMDB API key(s)](https://www.omdbapi.com/) in the `.env.default` file. Then, copy and rename it to `.env`.

> Note: The *MODEL_VERSION* variable pins the used model for the inference, but defines also the saving path for the training. Thus, if retraining the model with the same parameters and the same *MODEL_VERSION*, the old model will be **overwritten**.


## Architecture

All the code is centralized in the `core` folder. There, you will find multiple sub-folders:
- `data`, with the base and enriched datasets
- `models`, with the trained models
- `output`, with the temporary enriched datasets, and other output files
- `core/scripts`, with training and enrichment Python scripts
- `utils`, with common utils Python functions 


## Usage

### 1. Enrichment

Given the fact that the base dataset has very basic and short movie plotlines, it wasn't the best deal for training a semantic AI model. To resolve this problem, we decided to enrich our dataset with other sources.

Here, you can enrich the dataset with two sources (and thus two scripts), OMDB and Wikimedia. The first one gives better and more complete plotlines for the movies, but the free rate limits are very low. The second one gives more generic plotlines (from Wikipedia, indexed by IMDB ID), but is more easily accessed.

We made the choice to enrich from two sources to be able to compare their quality and have more options for the training process.

To start the enrichment process, you need to run the correct file in the `core/scripts` folder.
We recommend using the `uv` manager, as it can automatically read environment variables:
```sh
# For OMDB
uv run --env-file=.env enrich_omdb
# For Wikimedia
uv run --env-file=.env enrich_wiki
```

> Note: To use the script aliases, you may need to run this command first:
```sh
uv pip install -e .
```
> Alternatively, you can find the corresponding files in the `pyproject.toml` to run them yourself.

Each script will generate a new dataset in the `core/output` folder, that you can copy in the `core/data` folder to use it for the training.


### 2. Training

The training is quite straightforward, but can be a bit slow depending on the length of the dataset.

To shorten the process and use the best data, we've decided to truncate our dataset according to the following criteria:
- Non empty movie overview
- Average vote score above 0
- Minimal vote count above 20

> Note: Those filtering criteria were also used in the enrichment process to only enrich the data we needed.

With those minimal criteria, we were left with the "best" 50k or so elements of the dataset for training. After that, we decided to use only the elements that were enriched by both sources successfully, resulting in only 39k elements available.

The training process was a game of trial and error to find the best hyperparameters, as well as the correct data to vectorize for each film, without adding too much noise. We were left with:
- VECTOR_SIZE = 200
- WINDOW = 8
- MIN_COUNT = 3
- NB_EPOCHS = 50
- DM = 1

for Doc2Vec, and included for the vectorization:
- the base movie overview 
- the OMDB overview
- the Wikimedia overview
- the movie's genres
- 5 cast members
- the movie's director

All of that gave us a well-trained model with good performances.

To retrain the model, you can tweak those parameters, as well as the other training functions, and run the correct file in the `core/scripts` folder.
We recommend using the `uv` manager, as it can automatically read environment variables:
```sh
uv run --env-file=.env training
```

> Note: To use the script aliases, you may need to run this command first:
```sh
uv pip install -e .
```
> Alternatively, you can find the corresponding files in the `pyproject.toml` to run them yourself.

This script generate a new model file in the `core/models` folder, that can be used for the inference.


### 3. Inference

The inference part may be the quickest of the three. You only need to pass down one or more movie ID(s) to the model, if some were known from the training then the model already know the most similar movies, else it will infer a vector on the go and compare it to its vector map.

Thanks to the model being lightweight (because trained on "only" 39k elements) we can have our results in less than a second, which is very convenient for an API integration.

To run the inference yourself, make sure that the .env parameters that defines the movie are up to date with the model version that will be used. Then, put one or more movie ID(s) in the `movie_ids` variable of the script `core/scripts/inference.py`, or use the `get_random_movie_id` method to suit your needs.

Finally, you only need to run the correct file in the `core/scripts` folder.
We recommend using the `uv` manager, as it can automatically read environment variables:
```sh
uv run --env-file=.env inference
```

> Note: To use the script aliases, you may need to run this command first:
```sh
uv pip install -e .
```
> Alternatively, you can find the corresponding files in the `pyproject.toml` to run them yourself.

This script will print out the recommended movies based on your input.
