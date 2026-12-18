<#
.SYNOPSIS
PowerShell runner for standalone skill repository ops-secrets-env-vault-hygiene.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/ops-secrets-env-vault-hygiene'
)

$ErrorActionPreference = 'Stop'
$SkillId = '436'
$SkillSlug = 'ops-secrets-env-vault-hygiene'
$RepoUrl = 'https://github.com/vbc-official/ops-secrets-env-vault-hygiene.git'

$RequiredInputs = @(
    @{ Field = 'Danh mục Secrets hiện có'; Detail = 'Database URL, JWT Secret, API Key thanh toán/AI/Email, SSH Private Key, Webhook Secret.' },
    @{ Field = 'Kho mã nguồn Git'; Detail = 'Danh sách repository cần rà soát lịch sử commit bằng gitleaks hoặc trufflehog.' },
    @{ Field = 'Công cụ quản lý tập trung'; Detail = 'Giải pháp dự kiến (Infisical, Doppler, AWS Secrets Manager, HashiCorp Vault hoặc GitHub Environments).' },
    @{ Field = 'Danh sách nhân sự được cấp quyền'; Detail = 'Ai có quyền xem/sửa biến môi trường của Dev, Staging và Production.' }
)
$Checklist = @(
    'Báo cáo quét Gitleaks/Trufflehog toàn bộ repository (0 secrets active còn sót).',
    'Tệp .gitignore và .env.example chuẩn hóa trong mỗi dự án.',
    'Kho lưu trữ Secrets tập trung (Vault/Infisical/GitHub Secrets) đã phân quyền theo môi trường.',
    'Quy trình Key Rotation định kỳ và danh sách hành động khi thu hồi quyền nhân sự.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Quản lý khóa bí mật, biến môi trường .env và xoay vòng API Key an toàn'
            Category = 'Hạ tầng Cloud, VPS, DevOps & SecOps'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
