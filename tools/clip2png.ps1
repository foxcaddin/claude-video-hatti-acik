param([string]$t)
Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
$i=[System.Windows.Forms.Clipboard]::GetImage()
if($i){$i.Save($t,[System.Drawing.Imaging.ImageFormat]::Png); "$($i.Width)x$($i.Height)"}else{'no image'}
