# Installs ROS 2 and the rover playground on Windows 10 or 11, inside WSL (Ubuntu 24.04).
#
# Open PowerShell from the Start menu and paste:
#   irm https://raw.githubusercontent.com/fahmeddd/osr-redesign/master/setup/install-windows.ps1 | iex
#
# It is safe to run again. Each step is skipped if it is already done, so after a
# restart, or if something fails, paste the same line again.

function Install-Rover {
    $distro = 'Ubuntu-24.04'
    $repo = 'https://github.com/fahmeddd/osr-redesign.git'
    $env:WSL_UTF8 = '1'   # makes wsl.exe print text that PowerShell can read
    $wsl = Join-Path $env:ProgramFiles 'WSL\wsl.exe'

    function Say($text) { Write-Host ''; Write-Host "== $text" -ForegroundColor Cyan }
    function Test-Distro { (& $wsl --list --quiet 2>$null) -contains $distro }

    Say 'Step 1 of 4: Windows Subsystem for Linux (WSL)'
    if (Test-Path $wsl) {
        Write-Host 'Already installed.'
    } else {
        Write-Host 'Windows will ask for permission to make changes. Choose Yes.'
        try {
            Start-Process wsl.exe -ArgumentList '--install', '--no-distribution' -Verb RunAs -Wait
        } catch {
            Write-Host 'WSL was not installed, because permission was not given.' -ForegroundColor Yellow
            Write-Host 'Paste the same line again and choose Yes. You need an administrator account.'
            return
        }
        Write-Host ''
        Write-Host 'Now RESTART your computer, then paste the same line again.' -ForegroundColor Yellow
        return
    }

    Say 'Step 2 of 4: Ubuntu 24.04'
    if (Test-Distro) {
        Write-Host 'Already installed.'
    } else {
        & $wsl --install -d $distro --no-launch
        if (-not (Test-Distro)) {
            Write-Host 'Ubuntu did not install.' -ForegroundColor Yellow
            Write-Host 'If you have not restarted since step 1, restart and paste the same line again.'
            Write-Host 'If you have, copy the message above and ask for help. It often means'
            Write-Host 'virtualization is turned off in the computer''s BIOS settings.'
            return
        }
    }

    Say 'Step 3 of 4: your Ubuntu account'
    $uid = "$(& $wsl -d $distro --exec id -u)".Trim()
    if ($uid -eq '0') {
        Write-Host 'Ubuntu will ask for a new username (lowercase letters) and a password.'
        Write-Host 'Nothing shows while you type the password. That is normal. Remember it.'
        Write-Host 'When you see a line ending in $, type:  exit' -ForegroundColor Yellow
        Write-Host ''
        & $wsl -d $distro --cd '~'
        $uid = "$(& $wsl -d $distro --exec id -u)".Trim()
    }
    if ($uid -notmatch '^[1-9][0-9]*$') {
        Write-Host 'The Ubuntu account is not set up yet. Paste the same line again.' -ForegroundColor Yellow
        return
    }
    Write-Host 'Account ready.'

    Say 'Step 4 of 4: ROS 2 and the rover'
    Write-Host 'This downloads a few GB. It will ask for your Ubuntu password first.'
    $code = '~/osr_ws/src/osr-rover-code'
    $steps = @(
        'set -e',
        'sudo apt-get update',
        'sudo apt-get install -y git',
        'mkdir -p ~/osr_ws/src',
        "test -d $code || git clone $repo $code",
        "bash $code/setup/playground.sh"
    ) -join '; '
    & $wsl -d $distro --cd '~' --exec bash -c $steps
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'Setup stopped before it finished.' -ForegroundColor Yellow
        Write-Host 'Paste the same line again to retry. If it stops at the same place, copy the last 20 lines and ask for help.'
        return
    }

    $shortcut = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Rover playground.cmd'
    $launch = "@echo off`r`n" +
        "`"%ProgramFiles%\WSL\wsl.exe`" -d $distro --cd ~ --exec bash -ic `"ros2 launch osr_playground playground.launch.py`"`r`n" +
        "pause`r`n"
    [IO.File]::WriteAllText($shortcut, $launch)

    Say 'Done'
    Write-Host 'Double-click "Rover playground" on your desktop to watch the rover drive a square.'
    Write-Host 'For everything else, open "Ubuntu 24.04" from the Start menu.'
}

Install-Rover
