# script.ps1
param(
    [Parameter(Mandatory=$true)]
    [string]$FolderPath,
    [Parameter(Mandatory=$true)]
    [string]$CsvFile = ""
)

# Check if folder exists
if (-not (Test-Path $FolderPath -PathType Container)) {
    Write-Error "Folder '$FolderPath' does not exist"
    exit 1
}

# Get current directory where ps1 script is located
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonScript = Join-Path $scriptDir "main.py"

# Check if Python script exists
if (-not (Test-Path $pythonScript)) {
    Write-Error "Python script '$pythonScript' not found in '$scriptDir'"
    exit 1
}

# Get all files in the specified folder
$files = Get-ChildItem -Path $FolderPath -File

# Group files by name (without extension)
$fileGroups = $files | Group-Object { [System.IO.Path]::GetFileNameWithoutExtension($_.Name) }

# Process each group
foreach ($group in $fileGroups) {
    $jpgFile = $null
    # Look for CSV and JPG files in the group
    foreach ($file in $group.Group) {
        if ($file.Extension -eq '.png') {
            $jpgFile = $file.FullName
        }
    }
    
    # If both files found, call Python script
    if ($jpgFile) {
        Write-Host "Processing files:"
        Write-Host "  CSV: $csvFile"
        Write-Host "  JPG: $jpgFile"
        # Call Python script
        $pythonArgs = @(
            "run"
            "`"$pythonScript`""
            "`"$jpgFile`""
            "`"$csvFile`""
        )
        
        Write-Host " ARGS $pythonArgs"
        
        try {
            # Run Python script
            $process = Start-Process -FilePath "uv" `
                -ArgumentList $pythonArgs `
                -NoNewWindow `
                -Wait `
                -PassThru
            
            if ($process.ExitCode -eq 0) {
                Write-Host "  Successfully processed" -ForegroundColor Green
            }
            else {
                Write-Host "  Error during processing (code: $($process.ExitCode))" -ForegroundColor Red
            }
        }
        catch {
            Write-Error "Error running Python script: $_"
        }
    }
}

Write-Host "Processing completed" -ForegroundColor Green