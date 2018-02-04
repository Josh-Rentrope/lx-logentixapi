#curl 'http://osrm.logentix.com:5000/route/v1/driving/-82.322323,27.999936;-81.378643,28.554618?alternatives=3&annotations=duration'
#curl 'http://osrm.logentix.com:5000/route/v1/driving/-81.596794,28.279584;-81.280008,28.770220?alternatives=3&annotations=duration'
#curl 'http://osrm.logentix.com:5000/route/v1/driving/-82.718658,27.656992;-81.650284,30.459568?alternatives=3&annotations=duration'

import urllib2, ast, pickle, json
import functools
import xml.etree.ElementTree as ET
#nodePositions = {}
#try:
#nodePositions = pickle.load( open( "florida.grf", "rb" ) )
#print("Florida Graph Loaded")
#except:
#nodePositions.update(dict(nodePositions)) 
#print(nodePositions)
#print("Potential Optimization of " + str(len(nodePositions.keys())) + " Nodes")
OSMFACT = .8
def getPossiblePaths(pointArray, alterN = 3):
	retDict = {}
	#print(("http://osrm.logentix.com:5000/route/v1/driving/%s,%s;%s,%s?alternatives=%s&steps=true" % (pointArray[0][1],pointArray[0][0],pointArray[1][1],pointArray[1][0],alterN)))
	retDict = json.loads(urllib2.urlopen(("http://osrm.logentix.com:5000/route/v1/driving/%s,%s;%s,%s?alternatives=%s&steps=true" % (pointArray[0][1],pointArray[0][0],pointArray[1][1],pointArray[1][0],alterN))).read())
		
	return retDict

#def getPossiblePaths(pointArray, alterN = 3):
#	return ast.literal_eval(urllib2.urlopen("http://osrm.logentix.com:5000/route/v1/driving/%s,%s;%s,%s?alternatives=%s&steps=true" % (pointArray[0][1],pointArray[0][0],pointArray[1][1],pointArray[1][0],alterN)).read())

def getPathEstimates(fromP,toP,alterN = 3):
	result = getPossiblePaths([fromP,toP],alterN);
	#print(result)
	optRoute = None
	duration = -1
	for route in result["routes"]:
		if float(route["duration"]) < duration or duration == -1:
			duration = float(route["duration"]);
			optRoute = route;
			
	
	
	#route["legs"][0]["annotation"]["positions"] = []
	#for i in route["legs"][0]["annotation"]["nodes"]:
	#	if	(i not in nodePositions.keys()):
	#		xmlN = urllib2.urlopen("http://api.openstreetmap.org/api/0.6/node/" + str(i)).read()
	#		root = ET.fromstring(xmlN)
	#		nodePositions.update({i:[float(root[0].attrib["lat"]),float(root[0].attrib["lon"]),[1 for x in range(96)]]})
	#print(route["legs"][0]["annotation"]["nodes"])
	#print(len(route["legs"][0]["annotation"]["nodes"])-1)
	#for i in range(len(route["legs"][0]["annotation"]["nodes"])-1):	
		#print(i)
		#if((route["legs"][0]["annotation"]["nodes"][i]) in nodePositions.keys()):
			#print(nodePositions[str(route["legs"][0]["annotation"]["nodes"][i])])
		#route["legs"][0]["annotation"]["positions"].append([
		#	(float(nodePositions[str(route["legs"][0]["annotation"]["nodes"][0][i])][0])+float(nodePositions[str(route["legs"][0]["annotation"]["nodes"][0][i+1])][0]))/2,
		#	(float(nodePositions[str(route["legs"][0]["annotation"]["nodes"][0][i])][1])+float(nodePositions[str(route["legs"][0]["annotation"]["nodes"][0][i+1])][1]))/2 ])
		#print(i)
	return {'optimalRoute':route,'allRoutes':result["routes"]}
		
def getCostMatrices(allN):
	retArray = []
	currentNode = []
	
	#print(len(allN))
	for i in allN:
		currentNode = []
		for j in allN:
			currentNode.append(getPathEstimates(i,j,0))
		
		retArray.append(currentNode)
	return retArray

def compare(item1, item2):
    if item1[-1] < item2[-1]:
        return -1
    elif item1[-1] > item2[-1]:
        return 1
    else:
        return 0

#sorted(lst, key=functools.cmp_to_key(compare))


def recursiveHelper(currentNode, choices,allN, cM,fullLoop = True, currentPath = [],currentDeltaT = 0):
	#print(currentNode)	
	if(currentPath == []):
		currentPath = [[[],choices,currentDeltaT]]
	retArray = []
	distance = 0;
	choice = choices[0];
	currentChoice = currentPath.pop(0) 
	currentChoice[0].append(currentNode);
	
	while(True):
		if(len(retArray) == 2):
			break
		if(len(currentChoice[1])==0 and (currentChoice[0][-1] == 0 and fullLoop or not fullLoop )):
			retArray.append(currentChoice);
		for i in currentChoice[1]:
			if cM[currentNode][i]["optimalRoute"]["weight"]!=0 and cM[currentNode][i]["optimalRoute"]["distance"]!=0:
				newChoice = [currentChoice[0] + [i], [x for x in currentChoice[1] if x != i ]  ,currentChoice[2] + cM[currentNode][i]["optimalRoute"]["duration"]]
				currentPath.append(newChoice)
		currentPath = sorted(currentPath, key=functools.cmp_to_key(compare))
		currentChoice = currentPath.pop(0) 
		currentNode = currentChoice[0][-1]
		#print(currentPath[0])
	return retArray

def TSPConstaintSolver(startN,destinations):
	allN = destinations
	allN.append(startN)
	#allN.insert(0,startN)
	
	cM = getCostMatrices(allN)
	
	result = recursiveHelper(len(allN)-1,range(0,len(allN)-1),allN,cM)
	return {"cM":cM,"order":result[0][0],"order_duration":result[0][2],"altorder":result[1],"altorder_duration":result[1][2]}
	
def TDRouteGenerator(startN,destinations):
	allN = destinations
	allN.append(startN)
	#allN.insert(0,startN)
	cM = getCostMatrices(allN)
	
	result = recursiveHelper(len(allN)-1,range(0,len(allN)-1),allN,cM, False)
	return {"cM":cM, "order":result[0][0],"order_duration":result[0][2],"altorder":result[1],"altorder_duration":result[1][2]}
	

#APP GOES HERE
from pycnic.core import WSGI, Handler

class Hello(Handler):
	def get(self, name="World"):
		return {
			"message": "Hello, {name}!".format(name=name),
		}
		
class Route(Handler):
	def get(self, name="World"):
		fromN = ast.literal_eval(self.request.args.get("from"));
		toN = ast.literal_eval(self.request.args.get("to"));
		time = int(self.request.args.get("time"));
		return getPathEstimates(fromN,toN)
	
#POST
"""
	startN = [lat,long]
	destN = [lat,long]|[lat,long]|...
	time = int
	
	example URLs:
	"http://127.0.0.1:8000/route?startN=[30.459568,-81.650284]&destN=[30.459568,-81.650284]|[30.483595,-81.603980]|[30.440411,-81.601239]|[30.418306, -81.598371]&time=8&annotations=true"
	
"""
class TSP(Handler):
	def get(self, name="World"):
		startN = ast.literal_eval(self.request.args.get("startN"));
		destinations = [ast.literal_eval(i) for i in self.request.args.get("destN").split("|")];
		time = int(self.request.args.get("time"));
		#print("Entering");
		return {"message":"Debugging", "destinations":destinations,"warehouse":startN,"calculations":TSPConstaintSolver(startN,destinations)}
	
	
class RouteTD(Handler):
	def get(self, name="World"):
		startN = ast.literal_eval(self.request.args.get("startN"));
		destinations = [ast.literal_eval(i) for i in self.request.args.get("destN").split("|")];
		time = int(self.request.args.get("time"));
		return {"destinations":destinations,"warehouse":startN,"calculations":TDRouteGenerator(startN,destinations)}

class app(WSGI):
	
    headers = [("Access-Control-Allow-Origin", "*")]
    routes = [
        ("/route", Route()),
        ("/api/route", Route()),
        ("/TSP", TSP()),
        ("/api/TSP", TSP()),
        ("/TSPTD", RouteTD()),
        ("/api/TSPTD", RouteTD()),
        ("/([\w]+)", Hello())
    ]

