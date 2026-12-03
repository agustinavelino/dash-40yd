import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1])
for z in b.Zones():
    for l in z.GetLayerSet().Seq():
        p=z.GetFilledPolysList(l)
        areas=sorted((p.Outline(i).Area()/1e12 for i in range(p.OutlineCount())), reverse=True)
        print(z.GetZoneName(), b.GetLayerName(l), 'islas:',len(areas), 'áreas mm²:',[round(a,1) for a in areas[:6]])
