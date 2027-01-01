# WBNmapgen is a programm by motte200
#
# The pourpose of this program is to generate maps!
# mapGen was originally developed for the Worldbuilding Nerds (WBN) discord server
#
# This programm uses pillow!

# Imports
from PIL import Image # type: ignore IDK why pylance doesn't like this
import random
import heapq
import time # only used for logging

# Version
MapGenVersion =  0.2

# Setting up Log File
settingsPath = ".\\settings.txt"

logFilePath = ".\\log.txt" 

with open(logFilePath,"w") as logFile:
    logFile.write(str(time.localtime()) + 
                  " WBN MapGen Log \n Thank you for using MapGen, for feedback, bug reports and questions: email MotteZweiHundertTausend@gmail.com \n \n"
                )

def log(author:str,message:str):
    with open("log.txt","a") as logFile:
        logFile.write(str(time.localtime()[3]) + ":" + str(time.localtime()[4]) + ":" + str(time.localtime()[5]) + " | " + author + ": " + message + "\n") 

# Setting up the functions
def interpretSettings():
    log("interpretSettings", "Starting setting interpretation")
    interpretedSettings = {"test": "This is a Test"}

    with open(settingsPath, "r") as file:
        for line in file:
            if not line == []:
                if not line[0] == "#":
                    if " :" in line and "[" in line and "]" in line:
                        settingName = line[0:line.index(":")-1]
                        settingValue = line[line.index("[")+1:line.index("]")]
                        interpretedSettings[settingName] = settingValue

    indexItterator = 0
    for key, value in interpretedSettings.items():
        # Tries to find more appropriate datatype then string first
        # DOES NOT CONVERT TO FLOAT OR INT!!!

        log("interpretSettings","working at Index: " + str(indexItterator))

        # checks if i should be a List and converts, searches for format | "{1,2}{5,4}"

        if value == "True" or value == "TRUE":
            interpretedSettings[key] = True # type: ignore
            
        elif value == "False" or value == "FALSE":
            interpretedSettings[key] = False # type: ignore
            
        elif "," in value:
            interpretedSettings[key] = value.split(",") # type: ignore
            
        log("interpetSettings",str(value) + " --> " + str(interpretedSettings[key]) + " as type " + str(type(value)))

        # Makes sure we have the correct Index
        indexItterator += 1

    log("interpretSettings", "Finished setting interpretation")
    return interpretedSettings

def debugExporter(data:list,name:str): # Passes it along if the check passes
    if seti["DebugMode"] == True:
        debugExportImg(data,name)


def debugExportImg(data:list,name:str): # makes pretty debug graphs
    log("debugExportImg","Starting debug Image Export")
    # Create a new RGB image
    lHeight = len(data)
    lWidth = len(data[0])
    img = Image.new("RGB", (lWidth, lHeight), color="green")

    pixels = img.load()

    seedColorRefrence = []
    seedColor = []

    colorRng = random.Random(32)

    for y in data:
        for x in y:
            if not x in seedColorRefrence:
                seedColorRefrence.append(x)
                seedColor.append((colorRng.randint(0,255),colorRng.randint(0,255),colorRng.randint(0,255)))

    for y in range(len(data)):
        for x in range(len(data[y])):
            pixels[x,y] = seedColor[seedColorRefrence.index(data[y][x])]

    # Save as png
    img.save(name + ".png")
    log("debugExportImg","finished debug Image Export")

def generateSeeds(inputCanvas:list,seedAmount:int,rng): # generates multiple random positions to be used as seeds
    log("generateSeeds","generating seeds")

    def getRandomPosition(lWidth:int,lHeight:int,rng): # generates a random position
        ranX = rng.randint(0,lWidth-1)
        ranY = rng.randint(0,lHeight-1)
        return [ranX,ranY]
   
    seeds = []

    for i in range(seedAmount):
        seeds.append(getRandomPosition(len(inputCanvas[0]),len(inputCanvas),rng))

    log("generateSeeds","seeds generated")
    return seeds

def growSeeds(seeds:list,inputCanvas:list,rng): # grows the seeds
    log("growSeeds","initzialising seed growth")
    workingCanvas = [row.copy() for row in inputCanvas]
    workingCanvas.append([-1,1])

    height = len(inputCanvas)
    width = len(inputCanvas[0])
    
    distances = [[float("inf") for x in range(width)] for y in range(height)]
    distances.append([float("inf"),float("inf")])

    growthCosts = [[rng.randint(0,10) for x in range(width)] for y in range(height)]
    growthCosts.append([1,1])

    # Priority queue: (total_cost, x, y, seed_id)
    queue = []

    # Place the seeds on canvas
    for seedID, (x, y) in enumerate(seeds):
        distances[y][x] = 0 
        workingCanvas[y][x] = seedID
        heapq.heappush(queue, (0, x, y, seedID))

    # set the relative directions
    directions = [
        (0,1), # up
        (0,-1), # down
        (1,0), # left
        (-1,0) # right
    ]

    # main queue loop
    log("growSeeds","starting seed growth")
    while queue:
        currentCost, x, y, seedID = heapq.heappop(queue)

        # ignore outdated queue entries
        if currentCost > distances[y][x]:
            continue
        # convert relative directions to absolute positions
        for dx, dy in directions:
            nx = x + dx
            ny = y + dy

            # Handle crossing the north or south pole
            if ny < 0:
                ny = height
                nx = 0

            elif ny >= height:
                ny = height
                nx = 1

            # Wrap horizontally
            nx %= width


            newCost = growthCosts[ny][nx] * ((seedID % 2)+1) + currentCost 

            if newCost < distances[ny][nx]:
                distances[ny][nx] = newCost
                workingCanvas[ny][nx] = seedID

                heapq.heappush(queue,(newCost,nx,ny,seedID))

    workingCanvas.pop(-1)
    log("growSeeds","finished seed growth")
    return workingCanvas

def landAssigner(data:list):
    log("landAssigner","starting land assignment")
    workingCanvas = [row.copy() for row in data]

    # Create a new RGB image
    lHeight = len(data)
    lWidth = len(data[0])

    for y in range(lHeight):
        for x in range(lWidth):
            if data[y][x] % 10 > 1: # colors in 1 5th as land
                workingCanvas[y][x] = 0 # water
            else:
                workingCanvas[y][x] = 1 # land

    log("landAssigner","finished land assignment")
    return workingCanvas

def combiner(canvasOverlay, inputCanvas):
    log("combiner","initzializing combining")
    landID = set()
    workingCanvas = [row.copy() for row in inputCanvas]

    height = len(inputCanvas)
    width = len(inputCanvas[0])

    log("combiner","start combining")
    for y in range(height):
        for x in range(width):
            if not inputCanvas[y][x] in landID:
                if canvasOverlay[y][x] == 1:
                    if height * 0.1 < y < height * 0.9:
                        if width * 0.05 < x < width * 0.95:
                            landID.add(inputCanvas[y][x])

    for y in range(height):
        for x in range(width):
            if inputCanvas[y][x] in landID :
                workingCanvas[y][x] = 1
            else:
                workingCanvas[y][x] = 0

    log("combiner","finished combining")
    return workingCanvas

def borderShader(inputCanvas):
    log("borderShader","initzialising border shading")
    height = len(inputCanvas)
    width = len(inputCanvas[0])

    workingCanvas = [row.copy() for row in inputCanvas]

    directions = [
            (0,1), # up
            (0,-1), # down
            (1,0), # left
            (-1,0), # right
            (1,1), # upleft
            (-1,1), # upright
            (1,-1), # downleft
            (-1,-1) # leftdown
        ]

    log("borderShader","startin border shading")
    for y in range(height):
        for x in range(width):
            foundLand = 0
            foundWater = 0

            for dx, dy in directions:
                nx = x + dx
                ny = y + dy
    
                # Check map boundaries
                if not (0 <= ny < height):
                    continue
    
                if 0 > nx:
                    nx = width-1
                elif nx >= width:
                    nx = 0

                if inputCanvas[ny][nx] == 0:
                    foundWater += 1
                elif inputCanvas[ny][nx] == 1:
                    foundLand += 1


            if foundLand > 0 and foundWater > 0:
                for dx, dy in directions:
                    nx = x + dx
                    ny = y + dy
        
                    # Check map boundaries
                    if not (0 <= ny < height):
                        continue
        
                    if 0 > nx:
                        nx = width-1
                    elif nx >= width:
                        nx = 0

                    workingCanvas[ny][nx] = 2

    log("borderShader","finished border shading")
    return workingCanvas

def output(inputCanvas:list):
    log("output","starting outputing")
    img = Image.new("RGB", (int(seti["Width"]), int(seti["Height"])), color="green")
    
    pixels = img.load()

    for y in range(int(seti["Height"])):
        for x in range(int(seti["Width"])):
            if inputCanvas[y][x] == 0 : # water
                pixels[x,y] = (int(seti["WaterColor"][0]),int(seti["WaterColor"][1]),int(seti["WaterColor"][2]))
            elif inputCanvas[y][x] == 1: # Land
                pixels[x,y] = (int(seti["LandColor"][0]),int(seti["LandColor"][1]),int(seti["LandColor"][2]))
            else: # border
                pixels[x,y] = (int(seti["BorderColor"][0]),int(seti["BorderColor"][1]),int(seti["BorderColor"][2]))

    img.save("outputMap.png")
    log("output","finished outputing")

# ---- MAIN ----

# reads the settings
log("landAssigner","starting program initzialisation")
seti = interpretSettings()

# Setting up initial generated variables
seedRng = random.Random(int(seti["Seed"])) # initialize the Random class

mapCanvasPost = [[-1 for x in range(int(seti["Width"]))] for y in range(int(seti["Height"]))]

mapCanvas1 = [[-1 for x in range(int(seti["Width"]))] for y in range(int(seti["Height"]))]

mapCanvas2 = [[-1 for x in range(int(seti["Width"]))] for y in range(int(seti["Height"]))]

log("landAssigner","finished program initzialisation")

# first growth cycle
log("main","starting first growth cycle")

seeds = generateSeeds(mapCanvas1,int(seti["SeedAmount"]),seedRng)

mapCanvas1 = growSeeds(seeds,mapCanvas1,seedRng)

debugExporter(mapCanvas1,"Canvas1grownSeeds")

mapCanvas1 = landAssigner(mapCanvas1)

debugExporter(mapCanvas1,"Canvas1continents")

log("main","finished first growth cycle")

# second growth cycle
log("main","starting second growth cycle")

seeds = generateSeeds(mapCanvas2,int(seti["SeedAmount"]) * int(seti["LevelOfDetail"]),seedRng)

mapCanvas2 = growSeeds(seeds,mapCanvas2,seedRng)

debugExporter(mapCanvas2,"Canvas2grownSeeds")

log("main","finished second growth cycle")

# combining
log("main","starting combining")

mapCanvasPost = combiner(mapCanvas1,mapCanvas2)

debugExporter(mapCanvasPost,"combined")

log("main","finished combining")

# shading
log("main","starting shading")

if seti["Borders"] == True:
    mapCanvasPost = borderShader(mapCanvasPost)
    debugExporter(mapCanvasPost,"withBorders")

log("main","finished shading")

# outputing
log("main","starting outputing")

output(mapCanvasPost)

log("main","finished outputing")

log("main","Program is finished")
# End of program
