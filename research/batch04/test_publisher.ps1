# Offline test using a process-local mock GitHub CLI. No requests leave the process.
param([Parameter(Mandatory=$true)][string]$Publisher)
$ErrorActionPreference='Stop'
$rows=@(& $Publisher -ListOnly)
if($rows.Count -ne 10){throw 'Expected ten targets'}
$global:BatchTestRows=$rows
$global:BatchTestPRs=@{}
$global:BatchTestPosts=0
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
        $global:BatchTestPosts++
        $global:BatchTestPRs[$head]="https://example.invalid/pull/$global:BatchTestPosts"
        return $global:BatchTestPRs[$head]
    }
    throw 'Unexpected GitHub CLI arguments in mock'
}
try {
    $first=@(& $Publisher)
    $second=@(& $Publisher)
    if($first.Count -ne 10 -or $second.Count -ne 10 -or $global:BatchTestPosts -ne 10){throw 'Resume test failed'}
    if((Compare-Object $first $second)){throw 'Rerun printed different published targets'}
    Write-Output 'Publisher lists ten entries, creates ten simulated requests, and safely resumes.'
} finally {Remove-Item Function:\gh}
