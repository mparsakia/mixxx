# Prints the scale factor that gives the Paper skin enough width, or nothing if it has enough.
Add-Type -AssemblyName System.Windows.Forms
$needed = 1400
# This process does not know about scaling, so Windows reports the enlarged size.
$width = [Windows.Forms.Screen]::PrimaryScreen.Bounds.Width
$pixels = (Get-CimInstance Win32_VideoController | Measure-Object CurrentHorizontalResolution -Maximum).Maximum
if ($width -lt $needed -and $pixels -gt $width) {
    $factor = [Math]::Max($width / $needed, $width / $pixels)
    ([Math]::Ceiling($factor * 100) / 100).ToString([Globalization.CultureInfo]::InvariantCulture)
}
