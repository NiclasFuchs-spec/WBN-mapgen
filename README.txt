WBN Mapgen 1.0 was developed by Motte200,
for any questions or feedback, you can send me an E-mail or check out the GitHub.

/-----------------------------------------------------------------------------\
|  ||  ||  || ||==\\ |\\  ||   |\\  //|    /\    ||==\\ //==\\ ||=== |\\  ||  |
|  ||  ||  || ||__// ||\\ ||   ||\\//||   //\\   ||  || || ___ ||    ||\\ ||  |
|   \\//\\//  ||  \\ || \\||   || \/ ||  //==\\  ||==// ||  || ||=== || \\||  |
|    \/  \/   ||==// ||  \\|   ||    || //    \\ ||     \\==// ||=== ||  \\|  |
\-----------------------------------------------------------------------------/

The WBN Mapgen 1.0 is a python program that uses the inputed settings in settings.txt to generate a map! In this readme I will give a brief overview on how the algorithm works and I will explain the settings and what they do in Detail, as well as tell you how to actually use it. 

---{ How to use }---
Using mapgen is simple, you should have python 13.0.0 as well as the pillow 3.14.7 library installed. Other varisons might also work, you can definetly try, but no guarantees. If you have all that installed, it's as simple as changing the settings and running the script. Left of the double point is the variable Name and to the right, in the square brackets, is the value for said variable. Comments begin with #. There is a log file that tells you a bit what is happening.

---{ How does it work? }---
The WBN Mapgen 1.0 works bei generating cells and coloring them in and then applying shaders, this is done in a 4 step process.

0. The zeroth step is interpreting the settings, I will skip this as this is not relevant to how the map is actually made.

1. The first step is generating a first canvas filled with cells.
	This works by first generating seeds, placeing them on the canvas and then using Dijkstra's algorithm to determin the clsoest cell and the asigning each pixel on the canvas to that cell. To make the edges not as streight, random growth cost is also used. Additionally, all seeds/cells have an ID and the cells with even IDs grow double as fast. This gives the algorithm some much needed variance. At the end, every 5th cell is assigned as land and the rest as water

2. the second step is doing it again!
	We make another set of seeds, this time more (controlled by the level of Detail setting). These are then also grown. This leads to way more cells which are smaller. The function used is exactly the same as for the first step, so I will not explain it again. However, these cells are not yet assigned land and water.

3. The third step is combining!
	In the combining step we overlay the images and for every cell in the second canvas (the one with the small cells), we check if it overlaps any land in the firts. If that is so, it will become land. The rest is assigned water in the end. This makes large landmasses that are not fractalized.

4. The fourth step is shading
	Currently, there are just 2 shaders, the borders shader which adds borders and the output sheder, which output. This is what actually turns those bits to nice Colors we can choose.

extra. The extrath step is debug export
	If you enable debugging, the program will take a lot longer but output images of the inbetween states. These are: the first generated cells, the asigned land and water of the first cells, the second cells, the land and water after the combiner and, if you have borders enabled, the canvas after the borders are done. The Colors are randomly Chosen using RNG. 

---{ Settings Explained }---
DebugMode - Activates the debug mode, this does not produce additional logs, but instead outputs the canvases at some different points, see step exta Above.

Seed - An integer that is the seed that is used for the map! This is the best way of getting a different map!

SeedAmount - This controles how many seeds are used, a higher amount will give you more smaller contintent.

LevelOfDetail - This controles how detailed your coastline is, you don't want this too high. I found the sweet spot is around 15. This is a very expensive setting to increase so please be cautious!

Wdith - The width of the final image.

Height - The height of the final image

Borders - weather to draw borders, the size is set at 3 pixels wide.

LandColor - Color of the Land

WaterColor - Color of the Water

BorderColor - Color of the border

---{ Thank yous }---
I want to thank my friends who always support my projekts as well as the whole worldbuilding nerds discord server for inspiering me!

I also want to thank you for downloading the WBN mapgen! I mostly make these for myself but it makes me extremly happy if they are useful for someone else too!
