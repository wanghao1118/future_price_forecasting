"""Double-gated Local Search for paired, snapshot-bound trials."""
from .service import LocalNewsSearch, digest, _utc_timestamp
from .agents.time_gate import _apply_aihub_time_gate


class ReviewedLocalSearch(LocalNewsSearch):
    server_name = "local-search"
    review = staticmethod(_apply_aihub_time_gate)
    replay = None

    def _finish(self, directory, request, raw, gate, response, started_at, successful):
        if successful:
            before = response["articles"]
            if self.replay is None:
                released, decision = self.review(
                    self.case.get("question", ""), _utc_timestamp(self.boundary["cutoff_utc"]),
                    before, audit_dir=directory / "semantic-review")
                review = dict(decision, accepted_ids=[row["id"] for row in released],
                              input_sha256=digest(before))
            else:
                review = self.replay["review"]
                if review["input_sha256"] != digest(before):
                    raise ValueError("semantic_review_input_mismatch")
                released = [row for row in before if row["id"] in review["accepted_ids"]]
                if [row["id"] for row in released] != review["accepted_ids"]:
                    raise ValueError("invalid_semantic_release")
            gate.update(semantic_review=review, network_used=bool(before))
            response.update(articles=released, returned_count=len(released),
                            status="ok" if released else "no_results")
            if review.get("fatal"):
                response.update(status="failed", fatal=True, error=review["error"], articles=[], returned_count=0)
                successful = False
            elif (review["status"] != ("ok" if before else "skipped")
                  or review["checked"] != len(before) or review["accepted"] != len(released)
                  or review["rejected"] != len(before) - len(released)):
                raise ValueError("incomplete_semantic_review")
        return super()._finish(directory, request, raw, gate, response, started_at, successful)
