import urllib2, ast, pickle
import functools
import sys
import xml.etree.ElementTree
nodePositions = {}
#for i in route["legs"][0]["annotation"]["nodes"]:
#	if	(i not in nodePositions.keys()):
#		nodePositions.update({i:"Hello"});
#		xmlN = urllib2.urlopen("http://api.openstreetmap.org/api/0.6/node/" + str(i)).read()
#		root = ET.fromstring(xmlN)
#		nodePositions.update({i:[float(root[0].attrib["lat"]),float(root[0].attrib["lon"]),[0 for x in range(96)]]})#lat,lon,p[96]
try:
	pickle.load( open( "florida.grf", "rb" ) )
	print("Florida Graph Loaded")
except:
	print("File could not be found")


e = xml.etree.ElementTree.parse('/home/josh/Downloads/florida-latest.osm').getroot()
mapTuple = []
for atype in e.findall('node'):
    #print("Node", atype.get('id'), atype.get('lat'),atype.get('lon'),atype[0].get("v"))
	nodePositions.update({atype.get('id'): [atype.get('lat'),atype.get('lon'),[1 for x in range(96)]]})
#print(mapTuple)
print("Saving")
pickle.dump( nodePositions,open( "florida.grf", "wb" ) )
print("Florida Graph Saved")

sys.exit(0)
pathsTuple = []
links = {}
for way in e.findall("way"):
	nodes = []
	for node in way.findall("nd"):
		nodes.append(node.get("ref"))
	for i in nodes:
		nodesC = nodes[:]
		if links.get(i) == None:
			links[i] = []
		nodesC.remove(i)
		for j in nodesC:
			links[i].append(j)
	pathsTuple.append([way.get("id"), nodes,list(str(way.find("flow").get("func")).split(",")),list(str(way.find("contra").get("func")).split(","))])

def find_path(graph, start, end, path=[]):
        path = path + [start]
        if start == end:
            return path
        if not graph.has_key(start):
            return None
        for node in graph[start]:
            if node not in path:
                newpath = find_path(graph, node, end, path)
                if newpath: return newpath
        return None
	
def find_all_paths(graph, start, end, path=[]):
        path = path + [start]
        if start == end:
            return [path]
        if not graph.has_key(start):
            return []
        paths = []
        for node in graph[start]:
            if node not in path:
                newpaths = find_all_paths(graph, node, end, path)
                for newpath in newpaths:
                    paths.append(newpath)
        return paths
	
def getEdgeCost(paths,nodeA,nodeB, time=0):
	for path in paths:
		#print( path[1],nodeA,nodeB)
		if(nodeA in path[1] and nodeB in path[1]):
			return 1/float(path[2][time])
	return None

def getPathCost(path, time = 0):
	summary = 0
	for i in range(len(path)-1):
		try:
			summary += float(getEdgeCost(pathsTuple,path[i],path[i+1],time))
		except:
			return None
	return summary
		
def getLowestPath(paths,time = 0):
	score = 9223372036854775807
	retpath = None
	for path in paths:
		cost = getPathCost(path,time)
		if (cost < score):
			retpath = path
			score = cost
			#print(score)
	return {'path':retpath,"cost":score}
	
#gg = find_path(links, '1', '2')
ff = find_all_paths(links, '1', '2')
#print(gg)
#print(ff)
#print (pathsTuple)

#cost = getPathCost(gg,0)
#print(cost)
aScore = getLowestPath(ff,3)
#print(aScore)

#print(mapTuple)
#print(links)
#print(pathsTuple)



from pycnic.core import WSGI, Handler

class Hello(Handler):
	def get(self, name="World"):
		return {
			"message": "Hello, {name}!".format(name=name),
			"data" : str(links)
		}
	
class Map(Handler):
	def get(self, name="World"):
		return {
			"map" : str(links)
		}
	
class Route(Handler):
	def get(self, name="World"):
		fromN = self.request.args.get("fromNode");
		toN = self.request.args.get("toNode");
		time = int(self.request.args.get("time"));
		aScore = getLowestPath(find_all_paths(links, fromN, toN),time)
		return aScore

class app(WSGI):
    routes = [
        ("/", Map()),
        ("/route", Route()),
        ("/([\w]+)", Hello())
    ]

