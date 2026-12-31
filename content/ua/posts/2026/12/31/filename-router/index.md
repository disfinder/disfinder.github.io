---
title: "Відкриваємо файл залежно від імені"
weight: 10
date: 2026-12-31T01:03:08-05:00
categories:
    - diary
tags:
    - software
    - 3dprint
---
Проблема: один і той самий формат файлу `3MF` треба відкривати двома різними програмами.
<!--more-->
## Простий випадок
Там всередині файлу багато всякого, і зокрема - один конкретний принтер, для якого цей файл призначений.

У простих випадках, коли стіл (print bed) однакового розміру, а принтери плюс-мінус схожі, можна обійтися одним файлом на декілька принтерів - [X1C](/docs/projects/hardware-tools/3d-printers/#bambulab-x1-carbon), [P1S](/docs/projects/hardware-tools/3d-printers/#bambulab-p1s), [X2D](/docs/projects/hardware-tools/3d-printers/#bambulab-x2d) і просто обрати потрібний при друкові та не зберігати.

## Другий слайсер

Але з появою [SnapMaker U1](/docs/projects/hardware-tools/3d-printers/#snapmaker-u1) у мене зʼявився другий слайсер, принзачений для цього принтера. Потім там же у настройках зʼявилися профайли для філаменту, які є парою (філамент+принтер). В теорії один слайсер може потягнути декілька принтерів, на практиці - BambuLab має свої фішки, Snorca Slicer - свої (і трошки глючний), тому треба таки два.

## Імена файлів
Я досить давно завів практику називати свої `3mf`-файли із префіксом принтера, для якого вони налаштовані - `A1m-`, `X1-`, `P1-`, додався ще от `U1-` і це виглядало як рішення. Принаймні я, як людина, бачу що це файл для Снапмейкера, клікаю правою і вибираю "Open With....". 


![alt text](image-1.png)

## Але [There must be a better way!](https://www.youtube.com/watch?v=UANN2Eu6ZnM&t=851s) подумав я і запитав у Клода. 

Клод сказав, що MacOS так не вміє, але запропонував рішення - написати програму-роутер:


```osascript
on open theFiles
        repeat with f in theFiles
                set p to POSIX path of f
                set n to do shell script "basename " & quoted form of p
                if n starts with "U1-" then
                        set appName to "Snapmaker Orca"
                else
                        set appName to "BambuStudio"
                end if
                do shell script "open -a " & quoted form of appName & " " & quoted form of p
        end repeat
end open
```

## Результат

Як буває із LLM, сталося не так, як обіцялося і в результаті програма дещо складніша, зокрема через те, що я попросив зробити конфігурацію динамічною (на випадок якщо додасться третій слайсер - ми ж знаємо, що числа "два" не буває, є "нуль, один, багато") - тому маємо те, що маємо.

Але - воно працює, проблему вирішує.  
Беріть, якщо комусь треба. Ну чи своє навайбайте.


https://github.com/disfinder/3mf-router
