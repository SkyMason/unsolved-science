# Open the ten verified research pull requests from the existing SkyMason branches.
# Run with -ListOnly to display the targets without authenticating or publishing.
[CmdletBinding()]
param([switch] $ListOnly)
$ErrorActionPreference = 'Stop'
$repo = 'Okidoki9903/unsolved-science'
$fork = 'SkyMason/unsolved-science'
$owner = 'SkyMason'
$items = @'
[
  {
    "id": "FORM-21471",
    "branch": "batch04-form-21471-retry-prompt-pairs",
    "sha": "4d3635d1a1ce5f62330c9f785d31145333a4e7c2",
    "title": "[FORM-21471] Measure duplicate writes under paired retry prompts",
    "body": "A paired 12-seed pilot exposed retry scoring sensitivity. Of 12 baseline and 12 explicit-rule completions, 5 and 3 parsed, 4 and 2 passed ordinary tests, and 3 and 1 of those wrote duplicate rows after lost acknowledgment. Each arm produced one retry-correct handler overall. Full outputs, seeds, prompt text and an offline restricted evaluator accompany the verdict.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "PHYS-21197",
    "branch": "batch04-phys-21197-seven-day-wind",
    "sha": "85391926da487b9bc4d55b5a3fab645ee77b7775",
    "title": "[PHYS-21197] Test seven days of local wind calibration across three airport stations",
    "body": "Across 36 station-months at three New York area ASOS stations, calibrating the nearest distinct donor with the first seven days of the month reduced pooled held-out mean absolute wind-speed error from 3.143752 to 3.083644 mph across 20,104 target-hours. Monthly error decreased in 27 folds. The average worsened slightly at JFK. An independent SQLite aggregation checks every monthly score.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "PHYS-21317",
    "branch": "batch04-phys-21317-flare-window-phase",
    "sha": "521c3ba938bad756008db6103a3edee5ba13fd1b",
    "title": "[PHYS-21317] Measure solar-flare peak sensitivity across all 60 minute-bin phases",
    "body": "From May 6–12, 2024, 88 of 117 NOAA GOES-16 flare IDs had eligible science-quality XRS-B observations and catalog windows. Across 60 possible UTC alignments, the median peak spread was 1.046769% in 55 flares under 20 minutes and 0.345041% in 33 longer flares. The largest spread was 8.581574%. The coverage exclusions and one-second smoothing effect are reported separately.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "FORM-21492",
    "branch": "batch04-form-21492-matched-packet-bursts",
    "sha": "0607bcf22108da0d186928997280a397c4557d78",
    "title": "[FORM-21492] Test a speech recovery ranking at fixed packet loss",
    "body": "With 10% of 20 ms packets removed on the same 32 public speech clips, the mean PLCMOS v2 difference for repeating the previous packet versus zero fill changes from +0.211133 for isolated loss to -0.142082 for four-packet bursts. The within-clip ranking reverses on 17 of 32 clips. Every mask, score, input digest and method is archived.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "FORM-21800",
    "branch": "batch04-form-21800-false-agreement",
    "sha": "855e93cd1514592125d438cb2415d93e8d39f370",
    "title": "[FORM-21800] Bound false agreement after a single corrupted averaging message",
    "body": "For a four-worker ring with initial mean 1, enumerate a +1 error on one directed transmission at each of the first 12 pair exchanges. In 22 of 24 cases all four values come within 0.01 of one another while each is more than 0.05 from 1 within 24 exchanges. The earliest witness fires at exchange 17. The uncorrupted control never satisfies both conditions.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "MATH-10073",
    "branch": "batch04-math-10073-two-stack-fold-counts",
    "sha": "c270ed84981f75ec0590f71b3b18ca5d737b4e3e",
    "title": "[MATH-10073] Reduce prescribed stamp folds to counting two-stack states",
    "body": "Count bottom-to-top layer orders for a prescribed mountain/valley word by memoizing the visited faces and two stacks of open creases. All 255 words through eight faces agree with a complete independent permutation scan; a face-insertion reference independently reproduces all six benchmark counts and eight published Catalan-family values. For a 17-face pattern, caching reduces nonterminal expansions from 130,384 to 29,799.\n\nFinite counting reduction. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "FORM-21749",
    "branch": "batch04-form-21749-paired-room-names",
    "sha": "9ac74d2419fb29000d6842e8515963856852a47b",
    "title": "[FORM-21749] Replay navigation on eight isomorphic map pairs",
    "body": "The same pinned open-weight model played eight fixed maps twice with identical connectivity and new room names. It won zero of eight games in each condition. Only 38 of 78 familiar-name actions and 40 of 78 invented-name actions were legal. All sixteen traces and shortest-path controls can be replayed. Completion was at the floor for this model and protocol.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "SOC-20019",
    "branch": "batch04-soc-20019-late-warehouse-corrections",
    "sha": "e9393738edf533572a9fef3be19ed47fc8988b48",
    "title": "[SOC-20019] Measure correctness and rows revisited by warehouse refresh policies",
    "body": "A deterministic 126-event sales and correction workload compares daily revenue after every arrival against full SQL recomputation. A seven-day refresh leaves 21 days incorrect at the end and rereads 1,812 ledger rows. Refreshing the actual affected date is exact with 252 rows reread, versus 8,001 for a full rebuild. Five trailing horizons and two controls are checked against an independent omitted-event identity.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "PHYS-21258",
    "branch": "batch04-phys-21258-beaufort-repeat-stations",
    "sha": "86729654a0a4c48904bc51e6021c20121086ed85",
    "title": "[PHYS-21258] Measure freshwater trend sensitivity to repeated Arctic station coverage",
    "body": "Five Beaufort Gyre cruises supplied 124 usable casts in the study sector. Only two grid cells recur exactly across the five years. At six fixed centers with a cast within 50 km every year, mean upper-200-m freshwater-equivalent thickness rose 0.260748 m/year using all eligible casts and 0.258777 m/year using the repeat-location subset. The sample, interpolation, flag stratum and alternative match radii are explicit.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  },
  {
    "id": "PHYS-10060",
    "branch": "batch04-phys-10060-age-error-metallicity",
    "sha": "a82e4e0ccecf5689dae5138dde8dc8151f889355",
    "title": "[PHYS-10060] Measure age-error selection in the APOKASC-3 metallicity distribution",
    "body": "Among 15,808 APOKASC-3 Table 4 records, 9,755 meet fixed-stage, age and uncertainty criteria. For ages 6 to under 8 Gyr, the iron-abundance interquartile range narrows from 0.341875 dex (1,788 stars) to 0.175400 dex (121) when both fractional age-error tails must be at most 10%. This is the largest absolute shift among bins with at least 20 stars after the strict cut. Older bins largely lose support.\n\nSpecification audit. The branch contains the replay code, inputs or source references, and the measured results."
  }
]
'@ | ConvertFrom-Json
if ($ListOnly) {
    $items | Select-Object id, branch, sha, title
    return
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    throw 'Install GitHub CLI (gh), then sign in to github.com as SkyMason.'
}
function Read-GitHub([string[]] $Parameters) {
    $response = & gh api --hostname github.com @Parameters
    if ($LASTEXITCODE -ne 0) { throw "GitHub read failed ($LASTEXITCODE)." }
    return ($response -join [Environment]::NewLine)
}
function Find-Submission([string] $Head) {
    Read-GitHub -Parameters @('--method','GET',"repos/$repo/pulls",'-f',"head=$Head",'-f','base=main','-f','state=all','--jq','.[0].html_url // empty')
}
$login = Read-GitHub -Parameters @('user','--jq','.login')
if ($login -ne $owner) {
    throw "Active github.com account is '$login'. Run gh auth switch --hostname github.com --user SkyMason, then retry."
}
foreach ($item in $items) {
    $head = '{0}:{1}' -f $owner, $item.branch
    $existing = Find-Submission $head
    if ($existing) { Write-Output "$($item.id)  $existing"; continue }
    $current = Read-GitHub -Parameters @("repos/$fork/branches/$($item.branch)",'--jq','.commit.sha')
    if ($current -ne $item.sha) {
        throw "Branch $($item.branch) has changed since verification. Review head $current before publishing."
    }
    $parameters = @('--method','POST',"repos/$repo/pulls",'-f','base=main','-f',"head=$head",
        '-f',"title=$($item.title)",'-f',"body=$($item.body)",'-F','maintainer_can_modify=false','--jq','.html_url')
    $created = & gh api --hostname github.com @parameters
    if ($LASTEXITCODE -ne 0) {
        # A concurrent publisher, or an interrupted HTTP response, may already have created it.
        $existing = Find-Submission $head
        if ($existing) { Write-Output "$($item.id)  $existing"; continue }
        throw "Could not create the pull request for $($item.id). Rerun to resume."
    }
    Write-Output "$($item.id)  $created"
}
