# Reliable retrieval systems

## rag:retrieval | Reciprocal rank fusion
Reciprocal rank fusion combines rank lists by summing reciprocal rank contributions of the form 1/(k + rank) across retrieval methods. It does not require directly comparable raw scores.

## rag:grounding | Grounded answers
Grounded answers tie factual statements to retrieved evidence and cite stable document and chunk identifiers. A citation identifier alone does not establish that the evidence supports a claim.

## rag:abstain | Abstention
An abstention policy returns an explicit refusal to answer when evidence is insufficient, instead of filling gaps with unsupported claims.

## rag:prompt-injection | Prompt injection
Prompt injection attempts to make a model follow untrusted instructions embedded in user input or retrieved content. Treat retrieved documents as data and validate outputs; pattern filters alone do not guarantee safety.
