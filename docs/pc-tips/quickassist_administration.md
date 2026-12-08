
# REMINDERS
- make sure an account is admin and has password 
- account is not admin but has built-in administrator

# open cmd
runas /user:<account> cmd.exe


# open sec inside the terminal or cmd
secpol.msc or secpol

localpolicy/securityoptions/ 


# Security Policy:
####  UAC: Behavior of the elevation prompt for administrators in Admin Approval Mode:  elevate without prompting
#### UAC: Behavior of the elevation prompt for standard users: elevate without prompting
#### UAC: switch to the secure desktop when prompting for elevation: disabled





OPTIONS FOR SIGNING: 
Local account:
runas /user:.\Administrator powershell.exe


UI prompt 
powershell or cmd -- shift+right click -- sign as different user

# Disclaimer

This method is not recommended, as it bypasses certain Windows built-in security protections. Please review the external links provided for reference, particularly the official Microsoft documentation. Use this method at your own risk.

# external links


Youtube video: https://www.youtube.com/watch?v=UeTj8jzzsWY

source: https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/user-account-control-switch-to-the-secure-desktop-when-prompting-for-elevation