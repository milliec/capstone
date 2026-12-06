"""The two "copy the wording exactly" checks on an extractor row (H-115). Plain code, no model.

A model can paraphrase, and a paraphrase of who a rule covers is a different rule. So code tests,
as the quote check does for the quote, that two fields repeat the source and nothing more.

  1. APPLICABILITY. The row's applicability sentence must occur word for word, as one unbroken
     piece, in the paragraph the row cites. Same string rule as the quote check (QN-1 in
     quote_check.py: whitespace folded, nothing else; case and punctuation count).

  2. ROLE. The responsible-role field holds exactly "not stated in source", or a party the
     document's text names, as it writes it. It must never be the applicability subject: the subject
     of "Registered entities shall file ..." is in the source, so "is it in the text" alone would
     accept it. A value that sits inside the row's applicability sentence is therefore refused.
     The party may be named in a neighbouring paragraph of the same document (a paragraph that says
     who may file for the fund), so the role is searched in the whole document, not only in the
     cited paragraph.

A failure does NOT drop the row and does NOT block approval (unlike a failed quote check): the row
is flagged at G1 and the specialist decides. These checks decide what the row's code flag says; no
model can overrule them.
"""

import re
from dataclasses import dataclass

from backend.domain.quote_check import normalise

# The one value the role field takes when the source names no filer. Spelt exactly, lower case.
NOT_STATED = "not stated in source"


@dataclass(frozen=True)
class CopyCheck:
    """The result for one check on one row. `mismatch` says why it failed (None when it passed)."""

    passed: bool
    mismatch: str | None = None

    @property
    def result(self) -> str:
        """'pass' or 'fail', the values the copy_checks table stores."""
        return "pass" if self.passed else "fail"


def check_applicability_copy(applicability_rule: str | None, paragraph_id: str | None,
                             paragraphs: dict[str, str]) -> CopyCheck:
    """Is the applicability sentence word for word in the paragraph the row cites?

    `paragraphs` is {paragraph_id: text}. A row with no paragraph, an unknown paragraph or an empty
    sentence fails: there is nothing to compare.
    """
    if not paragraph_id or paragraph_id not in paragraphs:
        return CopyCheck(False, f"The row cites {paragraph_id or 'no paragraph'}, so its applicability "
                                "sentence cannot be compared with the source.")
    wanted = normalise(applicability_rule or "")
    if not wanted:
        return CopyCheck(False, "The row has no applicability sentence.")   # "" is "in" every text
    if wanted not in normalise(paragraphs[paragraph_id]):
        return CopyCheck(False, f"The applicability sentence is not word for word in {paragraph_id}.")
    return CopyCheck(True)


def _names(value: str, text: str) -> bool:
    """Does `value` occur in `text` as whole words (not as part of a longer word)?"""
    return re.search(rf"(?<!\w){re.escape(value)}(?!\w)", text) is not None


def check_responsible_role(responsible_role: str | None, applicability_rule: str | None,
                           document_paragraphs: dict[str, str]) -> CopyCheck:
    """Is the role field "not stated in source", or a party this document names, and not the
    applicability subject?

    `document_paragraphs` is {paragraph_id: text} for the row's own document only.
    """
    role = normalise(responsible_role or "")
    if role == NOT_STATED:
        return CopyCheck(True)
    if not role:
        return CopyCheck(False, f'The role field is empty. It must be a party the source names, or "{NOT_STATED}".')
    if _names(role, normalise(applicability_rule or "")):
        return CopyCheck(False, f'The role "{role}" is part of the applicability sentence, which says '
                                f'who is covered, not who files. It must be a party the source names '
                                f'as the filer, or "{NOT_STATED}".')
    document_text = "\n".join(normalise(text) for text in document_paragraphs.values())
    if not _names(role, document_text):
        return CopyCheck(False, f'The role "{role}" is not a party the source names. It must be one '
                                f'as the source writes it, or "{NOT_STATED}".')
    return CopyCheck(True)
