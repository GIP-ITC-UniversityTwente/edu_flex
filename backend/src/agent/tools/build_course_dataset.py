import json
import sys
import logging

from src.agent.llm_client import get_llm_client
from src.agent.tools.course_enricher import CourseEnricher


logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
)

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')


def main():
    # Initialize LLM client and enrichment pipeline
    llm = get_llm_client()
    enricher = CourseEnricher(llm)

    # Helps detect early failures
    logging.info("Warming up model...")
    try:
        llm.generate("Return this JSON: {\"test\": true}")
        logging.info("Model ready.")
    except Exception as e:
        logging.error("Warmup failed: %s", e)

    # Loads raw course dataset
    with open("data/courses_raw.json", encoding="utf-8") as f:
        courses = json.load(f)

    enriched_courses = []

    # Process each course
    for i, course in enumerate(courses):

        # Progress logging
        logging.info("\nProcessing %d/%d: %s", i + 1, len(courses), course['title'])

        try:
            result = enricher.enrich(course)
        except Exception as e:
            # Skip failed items but continue pipeline
            logging.error("ERROR: %s", e)
            continue

        enriched_courses.append(result)

    # Save enriched dataset
    with open("data/courses_enriched-2.json", "w", encoding="utf-8") as f:
        json.dump(enriched_courses, f, indent=2, ensure_ascii=False)

    logging.info("\nSaved enriched dataset to data/courses_enriched.json")


if __name__ == "__main__":
    main()
