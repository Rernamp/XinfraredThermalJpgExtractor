# script.ps1
param(
    [Parameter(Mandatory=$true)]
    [string]$InputFolderPath,
    [Parameter(Mandatory=$true)]
    [string]$ResultedFolderPath
)


if (-not (Test-Path $InputFolderPath -PathType Container)) {
    Write-Error "Folder '$FolderPath' does not exist"
    exit 1
}


$images = Get-ChildItem -Path $InputFolderPath -Recurse -File -Filter *.png

foreach ($image in $images) {
    $inputImagePath = Join-Path -Path $InputFolderPath -ChildPath $image
    $image_description_file = Join-Path -Path (Get-Item $inputImagePath).DirectoryName -ChildPath ((Get-Item $inputImagePath).BaseName + "_minmax.txt")
    Write-Host $image_description_file
    Copy-Item $image_description_file -Destination $ResultedFolderPath
    $outputImage = Join-Path -Path $ResultedFolderPath -ChildPath $image
    ffmpeg -i "$inputImagePath" -vf "scale=iw*4:ih*4:flags=neighbor" "$outputImage"
}
