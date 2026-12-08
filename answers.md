GitHub: <repository link>
Commit: <commit hash>

1. AUC depends only on pairwise ordering: any strictly increasing transformation leaves every positive-negative comparison unchanged. I could also report the Brier score after calibrating cosine scores to estimated probabilities. It measures probability error, which AUC ignores, but calibration may be misleading when the test prevalence differs from deployment or when the scores are not probabilities.

2. I did not optimize a loss. I mapped each stock name and ticker to one of 16 fixed keyword groups and assigned that group a one-hot vector. Each investor vector is its normalized sum of group vectors, weighted by log(1 + reported position value) in its December 2025 holdings. Missing rows add no weight, although absence is not necessarily dislike. Sixteen groups lose company-specific and within-industry distinctions.

3. Yes. If investor vectors vary, ranking investors against one common stock vector can still correlate with the average investor's propensity to hold each listing, so Test 1 may be strong. Test 2 would score 0.5: both stocks have identical cosines to each investor, so actual and crossed sums tie. A high Test 1 result alone does not show that the space distinguishes which investor matches which company.

4. Banks could use the vectors to find likely cornerstone investors for a follow-on offering, because portfolio similarity can identify prospects; before trusting it, I would want mandate, capacity, and prior participation evidence. Investor relations teams could identify holders for targeted outreach, because sector overlap can suggest relevance; I would want engagement history and evidence about the investor's time horizon.

5. A reported position may be a hedge, index-related exposure, or a short-term trade rather than interest in the issuer's long-term prospects. Some relevant instruments and positions are also outside 13F reporting. A useful additional check would compare predictions with documented IPO order-book allocations or investor meeting/indication-of-interest data, which more directly capture demand, while accounting for access and selection bias.

6. A shared tool could reduce the advantage from better screening as its recommendations become common. Banks might compete on execution and relationships; issuers might adjust outreach or disclosure; investors might anticipate crowding or avoid being approached. Adoption could also make flows more correlated and amplify omitted-variable or data errors, so banks would need evidence of incremental value and monitor how behavior changes after deployment.
