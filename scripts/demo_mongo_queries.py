"""
Demonstrate required MongoDB operations for the COMP 642 report.

Run with: python -m scripts.demo_mongo_queries
(Requires Mongo running and seeded event_content.)
"""

from pprint import pprint

from repositories import event_content_repository as repo


def main() -> None:
    print("=== Indexes ===")
    pprint(repo.ensure_indexes())

    print("\n=== find by tag (AI) ===")
    pprint(repo.find_by_tag("AI"))

    print("\n=== find by speaker (dot notation) ===")
    pprint(repo.find_by_speaker_name("Maria Chen"))

    print("\n=== reviews rating >= 5 ===")
    pprint(repo.find_by_min_review_rating(5))

    print("\n=== genre Rock ===")
    pprint(repo.find_by_genre("Rock"))

    print("\n=== $and nested tag+room ===")
    pprint(repo.find_nested_combination("AI", "Grand Ballroom"))

    print("\n=== $elemMatch ===")
    pprint(repo.find_reviews_elem_match(5, user_id=1))

    print("\n=== projection ===")
    pprint(repo.find_with_projection("AI"))

    print("\n=== ageRestriction <= 18 ===")
    pprint(repo.find_age_restriction_lte(18))

    # Non-destructive update demo on a copy field, then unset-style cleanup
    print("\n=== update $set demoTag ===")
    result = repo.set_field(2, "demoTag", "mongo-demo")
    print({"matched": result.matched_count, "modified": result.modified_count})
    pprint(repo.find_by_event_id(2))

    print("\n=== update $pull review userId=999 (no-op if absent) ===")
    pull = repo.pull_review(2, user_id=999)
    print({"matched": pull.matched_count, "modified": pull.modified_count})

    print("\n=== cleanup demoTag ===")
    repo.set_field(2, "demoTag", None)
    # Prefer unsetting; $set null is fine for demo visibility
    from core.mongo import get_event_content_collection

    get_event_content_collection().update_one(
        {"eventId": 2},
        {"$unset": {"demoTag": ""}},
    )

    print("\nDone.")


if __name__ == "__main__":
    main()
