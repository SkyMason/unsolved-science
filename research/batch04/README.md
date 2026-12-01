# Unsolved Science Batch 04

Ten bounded research contributions. Each candidate has a separate branch based on upstream `main` at `3659cd2a572de338338ebf9c51543e7b9771a236`. Nine are specification audits and one is a finite counting reduction. Each linked folder contains its submission record, replay instructions and results.

| Problem | Measured result |
|---|---|
| [FORM-21471](https://github.com/SkyMason/unsolved-science/tree/4d3635d1a1ce5f62330c9f785d31145333a4e7c2/submissions/solutions/FORM-21471) | One of 12 generated handlers per prompt arm was retry-correct. Parsing and ordinary-test pass rates differed. |
| [PHYS-21197](https://github.com/SkyMason/unsolved-science/tree/85391926da487b9bc4d55b5a3fab645ee77b7775/submissions/solutions/PHYS-21197) | Seven local days changed pooled wind MAE from 3.143752 to 3.083644 mph over 20,104 held-out station-hours. |
| [PHYS-21317](https://github.com/SkyMason/unsolved-science/tree/521c3ba938bad756008db6103a3edee5ba13fd1b/submissions/solutions/PHYS-21317) | The median minute-bin phase effect was 1.046769% for 55 shorter versus 0.345041% for 33 longer flares. |
| [FORM-21492](https://github.com/SkyMason/unsolved-science/tree/0607bcf22108da0d186928997280a397c4557d78/submissions/solutions/FORM-21492) | At identical 10% loss, the mean repeat-minus-silence PLCMOS contrast switched from +0.211133 to −0.142082. The ranking flipped on 17/32 clips. |
| [FORM-21800](https://github.com/SkyMason/unsolved-science/tree/855e93cd1514592125d438cb2415d93e8d39f370/submissions/solutions/FORM-21800) | 22/24 single corruptions produced false agreement by exchange 24. The earliest witness occurred at exchange 17. |
| [MATH-10073](https://github.com/SkyMason/unsolved-science/tree/c270ed84981f75ec0590f71b3b18ca5d737b4e3e/submissions/solutions/MATH-10073) | Two-stack counts matched all 255 fold words through eight faces. Memoization reduced expansions on all six larger benchmarks. |
| [FORM-21749](https://github.com/SkyMason/unsolved-science/tree/9ac74d2419fb29000d6842e8515963856852a47b/submissions/solutions/FORM-21749) | The model won 0/8 games under each naming scheme. All 16 observed trajectories and shortest distances are archived. |
| [SOC-20019](https://github.com/SkyMason/unsolved-science/tree/e9393738edf533572a9fef3be19ed47fc8988b48/submissions/solutions/SOC-20019) | A seven-day policy left 21 daily totals incorrect. Refreshing affected dates stayed exact while reading 252 logical ledger rows versus 8,001 for full rebuilds. |
| [PHYS-21258](https://github.com/SkyMason/unsolved-science/tree/86729654a0a4c48904bc51e6021c20121086ed85/submissions/solutions/PHYS-21258) | Over five cruises, six shared 50-km centers gave 0.260748 versus 0.258777 m/year for all versus repeated casts. |
| [PHYS-10060](https://github.com/SkyMason/unsolved-science/tree/a82e4e0ccecf5689dae5138dde8dc8151f889355/submissions/solutions/PHYS-10060) | In the 6–8 Gyr bin, iron-abundance IQR narrowed from 0.341875 to 0.175400 dex as the sample fell from 1,788 to 121. |

## Publishing from PowerShell

Run `./publish.ps1 -ListOnly` to inspect the ten exact targets. Run `./publish.ps1` while authenticated to github.com as SkyMason to open upstream pull requests. The publisher checks for an existing PR in any state before writing and validates the branch head. It can be rerun after an interruption. A pull request remains subject to upstream review.

## Verification

The fork workflow checks each candidate against the upstream verifier and validates the archived experiment. For the two model studies, it scores the captured model outputs or navigation traces offline. Their pinned-weight generation scripts and original run evidence are in the candidate branches. The Windows check downloads the publisher, verifies its SHA-256 digest, then simulates an interrupted publication and confirms that resuming returns all ten links without duplicate requests.
