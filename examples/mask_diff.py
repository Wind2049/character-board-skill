"""Synthetic in-memory pixel demonstration, NOT a real-image editing tool."""
import json
WIDTH, HEIGHT = 32, 48
WHITE, FACE, EDGE, BODY = (255,255,255), (185,139,113), (55,80,102), (112,151,173)
# Rectangular fictional head contour, with a deliberately known 7 x 8 interior.
HEAD = {(x,y) for x in range(11,20) for y in range(3,13)}
INTERIOR = {(x,y) for x in range(12,19) for y in range(4,12)}
CONTOUR = HEAD - INTERIOR

def demonstrate():
    result = []
    for row in ("head","body"):
        for view in ("front","back","left_profile","right_profile"):
            original = [[WHITE for _ in range(WIDTH)] for _ in range(HEIGHT)]
            for x,y in CONTOUR: original[y][x]=EDGE
            for x,y in INTERIOR: original[y][x]=FACE
            if row=="body":
                for y in range(13,43):
                    for x in range(8,23): original[y][x]=BODY
                if view=="back":  # fictional long hair reaches below shoulders
                    for y in range(13,28):
                        for x in (10,11,18,19): original[y][x]=EDGE
            allowed = INTERIOR if row=="body" and view!="back" else set()
            edited = [line[:] for line in original]
            for x,y in allowed: edited[y][x]=WHITE
            changed = {(x,y) for y in range(HEIGHT) for x in range(WIDTH) if original[y][x]!=edited[y][x]}
            result.append({"row":row,"view":view,"changed_inside":len(changed & allowed),"changed_outside":len(changed-allowed),
                           "dimensions_unchanged":len(edited)==HEIGHT and all(len(line)==WIDTH for line in edited),
                           "contour_unchanged":all(original[y][x]==edited[y][x] for x,y in CONTOUR)})
    return result

if __name__=="__main__":
    print(json.dumps({"synthetic_only":True,"tile_dimensions":[WIDTH,HEIGHT],"views":demonstrate()},indent=2))
