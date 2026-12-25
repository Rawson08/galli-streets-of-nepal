"""Real OSM road widths and tags shared by deck exports and terrain benches."""
import re
def number(v):
    if v is None:return None
    m=re.search(r'\d+(?:\.\d+)?',str(v));return float(m.group()) if m else None
def road_fields(tags):
    cls=tags.get('highway','primary');oneway=tags.get('oneway') in ('yes','1','-1');lanes=number(tags.get('lanes'))
    lane_source='OSM lanes' if lanes else 'rule: 1 for one-way, 2 for major two-way roads'
    lanes=int(lanes or (1 if oneway else 2));width=number(tags.get('width'));width_source='OSM width' if width else 'rule: 3.2 m lanes + 0.8 m shoulders each side'
    if width and ('ft' in tags.get('width','') or "'" in tags.get('width','')):width*=.3048
    return {'road_class':cls,'name':tags.get('name',''),'ref':tags.get('ref',''),'lanes':lanes,'width_m':width or (lanes*3.2+1.6),
            'lanes_source':lane_source,'width_source':width_source,'oneway':tags.get('oneway','no'),'left_hand_traffic':True,
            'bridge':tags.get('bridge') not in (None,'no'),'tunnel':tags.get('tunnel') not in (None,'no'),'layer':tags.get('layer','0'),'osm_tags':tags}
