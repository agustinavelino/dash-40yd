import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1])
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
for z in b.Zones(): print(z.GetZoneName(), 'llena' if z.IsFilled() else 'VACÍA', f'{z.GetFilledArea()/1e12:.0f} mm²')
b.Save(sys.argv[1])
