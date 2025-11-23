# Command Semantic Search and Translation Project

## Overview

    This project provides tools for semantic searching of Windows commands, command description classification using machine learning, and a translation utility.

Key components include:

    - **traincmd.py**: Main script for training a transformer-based model to classify command descriptions and predict commands from descriptions.
    - **predict.py**: Tool for semantically searching Windows commands and managing the command dataset.
    - **dataset_creator.py**: Utility to gather Windows command-line commands and generate command datasets.
    - **translater.py**: A separate utility to perform translations between languages using Google Translator.
    - **saved_model/**: Directory containing the trained transformer model and tokenizer.
    - **nltk_data/**: Required data files for natural language processing (stopwords, lemmatizer, etc.).

## Required Files & Folders

    - `traincmd.py`
    - `saved_model/`
    - `cmd_description_dataset.json`
    - `nltk_data/`
    - `predict.py`
    - `dataset_creator.py` (optional, for updating command datasets)
    - `cmd_commands.json` (used by predict.py)
    - `translater.py` (optional translation utility)
    - `language_settings.json` (translation config)

## Optional / Removable Files

- `results/checkpoint-*` folders: Intermediate model training checkpoints that can be removed if disk space is a concern.
- `train.py`: Utility example for command matching, not part of core workflow.
- Other temporary or JSON files not listed above can be reviewed and cleaned as necessary.

## Usage

    1. Ensure the dataset (`cmd_description_dataset.json`) and `nltk_data/` folder are present.
    2. To train the command classification model or use the pretrained model:
    ```bash
    python traincmd.py
    ```
    - This will train the model if not already saved in `saved_model/`, or load the existing model.
    3. To predict commands from textual descriptions:
    - Use the `predict_command(description)` function in `traincmd.py` or build your own script utilizing it.
    4. To semantically search Windows commands and manage command datasets:
    ```bash
    python predict.py --update
    python predict.py "search query"
    ```
    5. To use the translation utility:
    ```bash
    python translater.py
    ```
    - Interactively translate text and change language settings.

## Notes

    - The .gitignore file excludes training checkpoints, Python caches, and logs.
    - Keep the `saved_model/` directory and datasets to ensure prediction functionality.
    - The translation utility is independent and can be used separately.

---

For any questions or issues, please refer to the source code comments or contact the maintainer.
