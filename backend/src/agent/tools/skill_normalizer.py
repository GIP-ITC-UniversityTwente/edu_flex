from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SkillNormalizer:

    def __init__(self, threshold=0.75):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.threshold = threshold

        self.known_skills = []
        self.embeddings = []

        self.cache = {}

    def _embed(self, skill):
        """
        Embed a skill using the model, with caching to avoid repeated computation
        """
        if skill in self.cache:
            return self.cache[skill]

        emb = self.model.encode(skill)
        self.cache[skill] = emb
        return emb

    def normalize_skill(self, skill):
        """
        Normalize a single skill:
        - Checks if it is semantically similar to a previously seen skill
        - Return the existing skill if similarity exceeds threshold'
        - Otherwise, treats it as a new skill
        """

        emb = self._embed(skill)

        # fast exit if no known skills yet
        if not self.embeddings:
            self.known_skills.append(skill)
            self.embeddings.append(emb)
            return skill

        sims = cosine_similarity([emb], self.embeddings)[0]

        best_idx = sims.argmax()
        best_score = sims[best_idx]

        if best_score > self.threshold:
            existing = self.known_skills[best_idx]

            # prefer cleaner / shorter form
            if len(skill) < len(existing):
                self.known_skills[best_idx] = skill
                return skill

            return existing

        self.known_skills.append(skill)
        self.embeddings.append(emb)

        return skill

    def normalize_list(self, skills):
        """
        Normalize a list of skills:
        - Strips whitespaces
        - Deduplicated exact and semantically similar skills
        """
        normalized = []

        for skill in skills:

            skill = skill.strip()

            if not skill:
                continue

            norm = self.normalize_skill(skill)

            if norm and norm not in normalized:
                normalized.append(norm)

        return normalized