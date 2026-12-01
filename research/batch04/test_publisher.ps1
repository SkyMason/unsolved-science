# Offline test using a process-local mock GitHub CLI. No requests leave the process.
param([Parameter(Mandatory=$true)][string]$Publisher)
$ErrorActionPreference='Stop'
$rows=@(& $Publisher -ListOnly)
if($rows.Count -ne 10){throw 'Expected ten targets'}
$global:BatchTestRows=$rows
$global:BatchTestPRs=@{}
$global:BatchTestPosts=0
$global:BatchFailFourth=$true
function global:gh {
    $argv=@($args)
    $global:LASTEXITCODE=0
    if ($argv -contains 'user') { return 'SkyMason' }
    $endpoint=$argv | Where-Object {$_ -like 'repos/*'} | Select-Object -First 1
    if($endpoint -like '*/branches/*') {
        $branch=$endpoint.Split('/')[-1]
        return ($global:BatchTestRows | Where-Object {$_.branch -eq $branch}).sha
    }
    $head=($argv | Where-Object {$_ -like 'head=*'} | Select-Object -First 1).Substring(5)
    if($argv -contains 'GET'){return $global:BatchTestPRs[$head]}
    if($argv -contains 'POST'){
        if($global:BatchTestPRs.ContainsKey($head)){throw 'Duplicate POST in mock'}
        if ($global:BatchFailFourth -and $global:BatchTestPosts -eq 3) {
            $global:BatchFailFourth=$false
            $global:LASTEXITCODE=1
            return
        }
        $global:BatchTestPosts++
        $global:BatchTestPRs[$head]="https://example.invalid/pull/$global:BatchTestPosts"
        return $global:BatchTestPRs[$head]
    }
    throw 'Unexpected GitHub CLI arguments in mock'
}
try {
    $interrupted=$false
    try {
        & $Publisher | Out-Null
    } catch {
        if ($_.Exception.Message -notlike 'Could not create the pull request for *') { throw }
        $interrupted=$true
    }
    if (-not $interrupted -or $global:BatchTestPosts -ne 3) {
        throw 'Expected an interruption after the third simulated request'
    }
    $first=@(& $Publisher)
    $second=@(& $Publisher)
    if($first.Count -ne 10 -or $second.Count -ne 10 -or $global:BatchTestPosts -ne 10){throw 'Resume test failed'}
    if((Compare-Object $first $second)){throw 'Rerun printed different published targets'}
    Write-Output 'Publisher resumed after 3 simulated creations, completed all 10, and made zero duplicate requests on a full rerun.'
} finally {Remove-Item Function:\gh}
