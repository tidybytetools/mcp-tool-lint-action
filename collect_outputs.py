"""Collect action outputs and write the job summary for mcp-tool-lint-action."""
import json
import os
import sys


def main():
    report_path, sarif_path, source = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(report_path, encoding="utf-8") as f:
        rep = json.load(f)
    with open(sarif_path, encoding="utf-8") as f:
        sarif = json.load(f)
    if sarif.get("version") != "2.1.0" or not isinstance(sarif.get("runs"), list):
        sys.stderr.write("SARIF report is not valid SARIF 2.1.0\n")
        return 2
    out = {
        "score": rep["score"],
        "errors": rep["errors"],
        "warnings": rep["warnings"],
        "tokens": rep["estimatedTokens"],
        "sarif-file": sarif_path,
    }
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
        for k, v in out.items():
            f.write("%s=%s\n" % (k, v))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as s:
            s.write("### MCP Tool Lint: `%s`\n\n" % source)
            s.write("| Score | Errors | Warnings | Info | Estimated tokens |\n|---|---|---|---|---|\n")
            s.write("| %d/100 | %d | %d | %d | %d (budget %d) |\n\n" % (
                rep["score"], rep["errors"], rep["warnings"], rep["info"],
                rep["estimatedTokens"], rep["tokenBudget"]))
            for f in rep["findings"][:50]:
                msg = f["message"].replace("|", "\\|").replace("\n", " ")
                s.write("- **%s** %s - %s: %s\n" % (
                    f["level"].upper(), f["rule"], f.get("tool") or "(all tools)", msg))
            if len(rep["findings"]) > 50:
                s.write("- ... %d more findings in the SARIF report\n" % (len(rep["findings"]) - 50))
    return 0


if __name__ == "__main__":
    sys.exit(main())
