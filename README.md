Hi, my name is Erik. My github is Ero-crt, and this is my project for cs50 introduction to computer science.

### Warning! ###
I've used AI (specifically Claude), to get information on how to modify the registry in Windows 11 and also what
library I can use to make a simple and yet a beautiful appreance for my program. Furthermore, it helped me with
implementing the TWEAKS table, the design and the administrator access. However I confirm that the essence of the work is mine and I used the assistance from
Claude as elements of constructor.
I appreciate your understanding.

## Windows 11 Privacy Tweaker ###
#### Video Demo: https://youtu.be/aRo1GitOtoU?si=R8pVoPym2yXxZqbd

## Prelude ##
The idea of making a program which turns off the telemetry and all the tracking stuff which Microsoft has been bombarding us with occured a long time ago. I've been using apps downloaded from third-party websites, but my security was constantly
bothering me. So I decided to make an utility of mine which will be safe from any trojans and etc.

## The Purpose ##
The program applies certain tweaks to your system which is very, very recommended to be Windows 11.
The tweaks are:

Minimize Telemetry - Sets AllowTelemetry to 0, Home and Pro treat 0 as the lowest level they allow, while Enterprise and Education can go lower.

Disable Bing in Start Menu Search - Disables that annoying bing search while using the standard search.

Disable Tailored Experiences & Ad ID - You could've seen this anywhere. The system constantly collects data to make
your ads better and give some personalised tips, but I wouldn't say they're helpful.

Hide Copilot Taskbar Button - At first, I wanted to disable the whole copilot, but I decided to make it at least less annoying due to my inexperience. Win+C still can open it.

Stop Edge Running in Background - Microsoft Edge is one of the most useless browsers I ever know. It wastes a lot of
RAM, runs in the background without letting you know, is a Google Chrome copycat. They even recommend you not delete it when you try to install Google Chrome from their browser. I find it completely reasonable to
disable.

Hide Edge Sidebar - Disables the sidebar in Microsoft Edge.

## How does the program work ##

For starters, it uses the CustomTkinter library for its design to make a modern interface and sets a base appearance by making the theme dark and setting the colour to blue (commonly used and I like that colour).
By parallel, it accesses HKEY_LOCAL_MACHINE (machine wide) and HKEY_CURRENT_USER (only the current account) branches. These are the places where the work will be done. On 64-bit Windows, a 32-bit Python process can have some registry paths silently redirected to a separate 32-bit view. A setting written there might not be where Windows or Edge actually reads it. Forcing the 64-bit view makes sure your changes land in the right place.

Then, we start tweaking the Windows by stopping the Edge in the background. Microsoft Edge does not entirely work as an average browser, as it’s a built-in one. So we need to access it through the registry and give him instructions which it will read on startup. That’s the reason it may show “managed by your organisation”.

The tweaks class. It stores the options, what they do, and which registry values we apply to do our desired tweaks. Why a table? It makes it much easier to assign the buttons and prevent duplicating the same code over and over for each option.

Now the buttons.
When you switch an option, a toggle calls run, run calls apply or undo, which call reg_set or reg_del, then run writes [OK] or [ERR] to the log, and finally refresh re-reads the registry.
We delete the values instead of just reverting them because it’s just safer. Windows treats as default the absence of the value. Furthermore, it’s easier for our program to determine whether the option has been applied or not.

We use different branches HKEY_LOCAL_MACHINE for some tweaks and HKEY_CURRENT_USER for others simply because the things we need to tweak have different accesses, so are located in different locations in the registry. Furthermore, HKLM requires admin rights, that's why some options may be greyed out.

We shouldn't neglect the admin check. It checks if the user has admin rights. As we mentioned before, some tweaks  as disabling the telemetry or stopping Edge require them. We're checking whether the user has admin rights so the app doesn't fall apart when he does a tweak.

## Handling the Errors ##
A UAC window comes up when the user runs the program. It asks whether we can run this program with admin rights. Typically, you should answer yes or else, why did you even open this?
Ok so the user clicks no. The program will still run, but the features requiring admin accesss will be greyed out.

Or maybe the user tries to revert an option which hadn't been even tweaked yet. In that case, the program will just carry on.

The other errors are being shown in the logs if something is wrong.

## The Nuances and Compromises ##

1. This app works on Windows. It's reliable to run on 11, it might work on 10, but some features won't. It has no point to launch on Linux, because it's has entirely different structure from Windows.
1.1 This program's quality of work may also vary depending on the build you're using.

2. Windows updates. The menace of all kinds of programs like this. It can revert, modify or change entirely the options, so be careful with that.

3. Microsoft Edge can ignore the sidebar tweak if have a personal Microsoft account logged on

## How to use

First, install CustomTkinter by typing "pip install customtkinter" in your terminal.
Next, run main.py by writing "python main.py".
Finally, select "Yes" on the upcoming UAC window.
Have fun.
