STATUS: NOT REFUTED
BASIS: Exact two-sided binomial tests against 0.10 on each of 8 services (14 complete days, 2026-10-05 to 2026-10-18). Kept fraction and p-value for each service:
- auth-api: 692/6683 = 0.1035, p=0.338
- catalog: 722/7529 = 0.0959, p=0.241
- checkout: 435/4247 = 0.1024, p=0.591
- inventory: 330/3444 = 0.0958, p=0.427
- notifications: 580/5714 = 0.1015, p=0.708
- profile: 364/3776 = 0.0964, p=0.481
- search: 866/8881 = 0.0975, p=0.447
- shipping: 308/3472 = 0.0887, p=0.0273

Only shipping falls below 0.05. With a Bonferroni threshold of 0.05/8 = 0.00625 it does not reject. The Holm-adjusted p is 0.218 (0.0273 x 8).
REASONING: The hypothesis is that the sampler works in every service, so the plan's 1-in-20 limit on a wrong call applies to the whole set of 8 tests. It does not apply to each test separately. If each test is run at 5%, a correctly working sampler would get at least one rejection about 34% of the time (1 - 0.95^8). The single nominal rejection, shipping at 8.87% against 10%, is the kind of result chance produces at that rate. After correcting for the 8 tests, no service rejects. The data are therefore consistent with the specified 10% rate everywhere. This does not prove the sampler is correct. Shipping is worth re-checking with more data, but the data here do not justify calling the sampler faulty.
