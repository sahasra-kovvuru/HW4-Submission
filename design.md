# Design

## Information and cutoff

I used only the four supplied CSV files. The holdings input ends on 31 December 2025, and those reports became public before the assignment's 2 March 2026 cutoff. I did not download or use company information published later. The handout describes March and June 2026 outcomes, but those rows are not present in the supplied holdings or filings, so I could not measure the official three test scores.

## Shared representation

I assigned each stock to one of 16 broad industry and business groups using a deterministic, first-match set of keyword rules applied to its supplied company name and ticker. The order and terms are in `make_vectors.py`. A stock receives a unit vector with a 1 in its group's coordinate and 0 in the other 15 coordinates. This also gives a 2026 IPO a vector despite its lack of historical holdings. It uses only the supplied issuer name and ticker, not a description or claimed SIC code. The classification is an approximate proxy and can be wrong, especially for opaque names.

For each manager I summed `log(1 + value_usd)` across its 31 December 2025 positions, separately in each stock group, then L2-normalized the resulting 16-vector. A manager with no represented positions receives the normalized pooled exposure of all managers. Thus the manager's score for a stock is exactly its normalized share of historical log-dollar exposure in that stock's group. Scores use cosine only, as required.

## Rationale and limits

This is a simple cold-start baseline: it gives every issuer a vector and maps investors and companies into one space without using post-cutoff outcomes. The log transform limits domination by a few very large reported positions. A missing holding contributes no exposure; it is not proof of dislike, since 13F reports are incomplete and positions can be held for many reasons. Sixteen dimensions preserve only broad group exposure. They discard within-industry preferences, company-specific information, portfolio constraints, and relationships that the name rules fail to identify. The coarse taxonomy also produces many tied scores, limiting ranking quality.

## Validation status

I ran a limited historical analogue of Test 3: use each manager's Q3 2025 positions to form the sector exposure vector, then rank established stocks not held in Q3 by their Q4 2025 holdings. I grouped stocks by Q3 popularity quartile and averaged within-manager AUC over usable groups, then across managers. The sector score reached 0.5554 (128 of 200 managers had a usable score); a score based only on Q3 stock popularity reached 0.5155 on the same procedure. This one-quarter, established-stock check is not the official test and does not validate cold-start IPO predictions. The attachments lack the 2026 outcome labels, so the official scores and any claim of reaching 90/100 cannot be established from the available data.
