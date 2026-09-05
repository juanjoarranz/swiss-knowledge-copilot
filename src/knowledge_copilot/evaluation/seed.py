from pathlib import Path

import yaml


def load_seed(path: Path) -> dict:
    """Read a YAML seed file and return its parsed content as a dict.

    The file is read with UTF-8 encoding and parsed with ``yaml.safe_load``.
    Raise TypeError for non-mapping seed data or question entries.
    """
    seed_file = path.read_text(encoding="utf-8")
    seed = yaml.safe_load(seed_file)

    if not isinstance(seed, dict):
        raise TypeError("Seed data must be a mapping.")

    version = seed.get("version")
    if type(version) is not int or version != 1:
        raise ValueError("Seed version must be integer 1.")

    questions = seed.get("questions")
    if not isinstance(questions, list) or not questions:
        raise ValueError("Seed questions must be a non-empty list.")

    seen_ids: set[str] = set()
    for item in questions:
        if not isinstance(item, dict):
            raise TypeError("Each question must be a mapping.")

        question_id = item.get("id")
        question = item.get("question")
        if not isinstance(question_id, str) or not question_id.strip():
            raise ValueError("Question ID must be a non-empty string.")

        if question_id in seen_ids:
            raise ValueError(f"Duplicate question ID: {question_id}")

        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Question text must be a non-empty string: {question_id}")

        seen_ids.add(question_id)

    return seed
