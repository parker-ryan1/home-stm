"""usage: python add_bob.py main.asm.txt  - lets the hung group slide 5 mm each way, and states its materials"""
import re,sys
f=sys.argv[1]; t=open(f,encoding='utf8').read(); assert 'joint bob' not in t
HANG="spring, spring_45, spring_49, spring_53, spring_hook, spring_hook_46, spring_hook_50, spring_hook_54"
m=re.search(r'  use microscope = assembly\("microscope.step", without: \[([^\]]*)\]([^\n]*)\)\n  joint microscope_at = [^\n]*\n',t)
v=['viton_pad']+[f'viton_pad_{i}' for i in(24,25,26,28,29,30,31,33,34,35,36)]
mats=['"6061-T6"','stone: ["Granite", 2700 kg/m3]','tray: ["Plywood", 650 kg/m3]','dust_cover: ["Acrylic", 1180 kg/m3]','terminal_board: ["FR4", 1850 kg/m3]']+[f'{x}: ["Viton", 1850 kg/m3]' for x in v]+[f'eyebolt{s}: "304 stainless"' for s in('','_44','_48','_52')]
mat='' if 'material:' in m[2] else ', material: ['+', '.join(mats)+']'
t=t.replace(m[0],f'''  use microscope = assembly("microscope.step", without: [{m[1]}, {HANG}]{m[2]}{mat})
  // The tray and all it carries bob on the springs, and land on the catch pads.
  joint bob = prismatic(world, microscope.world, same_way: true, limit: -5..5 mm)
  use hangers = assembly("microscope.step", only: [{HANG}], material: "304 stainless")
  joint hangers_at = fixed(world, hangers.world, same_way: true)
''')
for p in "base_screws slider_washers slider_screws table_screws preamp_screws carrier_screws lid_screws terminal_spacers terminal_screws ground_washer ground_screw plate_saddle_screws cable_saddles".split():
    t,n=re.subn(rf'fixed\(({p}_at_{"0" if p=="cable_saddles" else chr(92)+"d+"}),',r'fixed(microscope.\1,',t); assert n,p
open(f,'w',encoding='utf8',newline='\n').write(t)
