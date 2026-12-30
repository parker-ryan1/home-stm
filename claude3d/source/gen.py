import json,sys
P=sys.argv[1]+"/project/"
def w(n,s): open(P+n+".txt","w",encoding="utf8",newline="\n").write("partdown 3\n"+s.strip()+"\n")
# ---------- fasteners
w("socket_screw.part",'''
part "Socket cap screw" {
  material "304 stainless"
  color "#b9bec4"
  bought
  designation "ISO 4762 M{d:mm} x {length:mm} A2"
  param d = 3 mm in 2..6 mm "Thread size"
  param length = 8 mm in 3..20 mm "Length under the head"
  param head_d = 5.5 mm in 3.8..10 mm "Head diameter"
  param hex = 2.5 mm in 1.5..5 mm "Hex key"
  sketch shank_plan on xy { rod = circle(d: d) }
  // The threaded shank, drawn plain at the thread's outer size.
  shank = extrude(shank_plan, length, down: true)
  sketch head_plan on xy { disc = circle(d: head_d) }
  // The head is as tall as the thread is wide.
  head = extrude(head_plan, d)
  // Rounds the head's rim.
  head_rim = fillet(edges(head.top, head.sides), d / 12)
  sketch key_plan on head.top { key = ngon(6, across: hex) }
  // Takes the hex key.
  socket = cut(key_plan, depth: d / 2)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("small_washer.part",'''
part "Small M2 washer" {
  material "304 stainless"
  color "#c9cdd2"
  bought
  designation "ISO 7092 M2 A2"
  param thick = 0.3 mm in 0.2..0.5 mm "Thickness"
  sketch plan on xy { ring = circle(d: 4.5 mm) - circle(d: 2.2 mm) }
  // Spreads the screw's load on thin aluminium.
  washer = extrude(plan, thick)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("slot_nut.part",'''
part "Slot 8 T-nut" {
  material "1018 steel"
  color "#8e959c"
  bought
  designation "Slot 8 T-nut, M{d:mm}, for 30 mm profile"
  param d = 6 mm in 3..6 mm "Thread size"
  // rough: outline of a common slide-in nut. Makers differ by a few tenths.
  sketch section on xz(-8 mm) {
    body = polygon([[-7.5 mm, -2.1 mm], [-7.5 mm, -4.3 mm], [-5.8 mm, -6.3 mm], [5.8 mm, -6.3 mm], [7.5 mm, -4.3 mm], [7.5 mm, -2.1 mm]])
    neck = rect(7.8 mm, 2.1 mm, center: [0, -1.55 mm])
    outline = body + neck
  }
  // Slides in the slot along Y and pulls up against its lips.
  nut = extrude(section, 16 mm)
  sketch bore_plan on xy { bore = circle(d: d) }
  // The thread, drawn at the screw's outer size.
  bore = cut(bore_plan)
  frame face = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
# ---------- profile: length along Z, section centred
w("profile_30.part",'''
part "30 mm aluminium profile" {
  material "6061-T6"
  color "#a9afb5"
  bought
  designation "Aluminium profile 30 x 30, slot 8, {length:mm}"
  param length = 400 mm in 100..600 mm "Length"
  let half = [[4.1 mm, 16 mm], [4.1 mm, 13 mm], [8.25 mm, 13 mm], [8.25 mm, 10.5 mm], [4.5 mm, 6 mm], [-4.5 mm, 6 mm], [-8.25 mm, 10.5 mm], [-8.25 mm, 13 mm], [-4.1 mm, 13 mm], [-4.1 mm, 16 mm]]
  sketch section on xy {
    bar = rect(30 mm, 30 mm, corner: 1.5 mm)
    slot_shape = polygon(half)
    centre = circle(d: 6.8 mm)
    outline = bar - spin(slot_shape, count: 4) - centre
  }
  // rough: a common slot 8 outline. Makers differ slightly.
  bar = extrude(section, length)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("corner_bracket.part",'''
part "28 mm corner bracket" {
  material "6061-T6"
  color "#d0d4d8"
  bought
  designation "Corner bracket 28 x 28 x 28, slot 8, die-cast"
  let size = 28 mm
  param leg = 4 mm in 3..5 mm "Leg thickness"
  param screw_at = 17 mm in 16..18 mm "Screw distance from the corner"
  sketch side_view on xz(-14 mm) {
    outline = polygon([[0, 0], [size, 0], [size, leg], [leg, size], [0, size]])
  }
  // The outside of the bracket, with its sloping edge.
  block = extrude(side_view, size)
  sketch room_plan on xz(11 mm) {
    room = polygon([[leg, leg], [40 mm, leg], [40 mm, 40 mm], [leg, 40 mm]], corner: [1.5 mm, 0, 0, 0])
  }
  // Leaves two 3 mm side webs, and room for the screw heads between them.
  room = cut(room_plan, depth: -22 mm)
  // Holes for the M6 screws, one in each leg.
  foot_hole = hole(block.bottom, at: [screw_at, 0], d: 6.6 mm)
  wall_hole = hole(block.left, at: [0, screw_at], d: 6.6 mm)
  frame corner = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}'''.replace("depth: -22 mm","depth: 22 mm"))
w("catch_block.part",'''
part "Catch block" {
  material "Birch plywood" (density: 680 kg/m3)
  color "#d3ab74"
  made by saw then drill
  or made by print, material "PETG"
  param side = 50 mm in 40..60 mm "Side"
  param height = 18 mm in 15..20 mm "Height"
  sketch plan on xy { outline = rect(side, side, corner: 2 mm) }
  // Stands on the bench under the tray, stuck down with double-sided tape.
  block = extrude(plan, height)
  // Takes the splinters off the top edge.
  top_edge = chamfer(edges(block.top, block.sides), 0.8 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("catch_pad.part",'''
part "Catch pad" {
  material "Neoprene rubber" (density: 1250 kg/m3)
  color "#33383d"
  made by cut then glue
  param thick = 5 mm in 3..6 mm "Thickness"
  sketch plan on xy { outline = rect(46 mm, 46 mm, corner: 2 mm) }
  // Softens the drop if a spring lets go.
  pad = extrude(plan, thick)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("cable_saddle.part",'''
part "Cable saddle" {
  material "Tough resin" (density: 1180 kg/m3)
  color "#4f86b8"
  made by print(process: "SLA")
  or made by print, material "PETG"
  param cable = 3 mm in 2..4 mm "Cable diameter"
  param squeeze = 0.4 mm in 0.2..0.6 mm "Squeeze on the cable"
  let half_span = 9.5 mm
  sketch front_view on yz(-7 mm) {
    middle = rect(13 mm, 8 mm, center: [0, 4 mm], corner: [0, 0, 1.5 mm, 1.5 mm])
    ears = rect(27 mm, 5 mm, center: [0, 2.5 mm], corner: [0, 0, 1 mm, 1 mm])
    channel = path([-cable / 2 - 0.1 mm, -1 mm], line([cable / 2 + 0.1 mm, -1 mm]), line([cable / 2 + 0.1 mm, cable / 2 - squeeze]), arc([-cable / 2 - 0.1 mm, cable / 2 - squeeze], through: [0, cable - squeeze]))
    outline = middle + ears - repeat(channel, at: [[-4 mm, 0], [0, 0], [4 mm, 0]])
  }
  // One pull-relief bar for three cables, each in its own groove.
  saddle = extrude(front_view, 14 mm)
  // Two M3 screws hold it down.
  screws = hole(saddle.bottom, at: [[0, -half_span], [0, half_span]], d: 3.4 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("terminal_spacer.part",'''
part "Terminal spacer" {
  material "Tough resin" (density: 1180 kg/m3)
  color "#e6e2d6"
  made by print(process: "SLA")
  sketch plan on xy { ring = circle(d: 5 mm) - circle(d: 2.3 mm) }
  // Lifts the terminal board 2 mm off the base.
  spacer = extrude(plan, 2 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
# ---------- electronics box, origin front left bottom
w("box_body.part",'''
part "Electronics box" {
  material "Aluminium casting alloy" (density: 2700 kg/m3)
  color "#aab1b8"
  bought
  or made by machine, material "6061-T6"
  designation "Die-cast aluminium box about 188 x 120 x 56"
  // rough: a common die-cast size. Measure the box that you buy before drilling.
  let wide = 188 mm
  let deep = 120 mm
  let tall = 52 mm
  let wall = 2.5 mm
  let row = 32 mm
  sketch plan on xy { outline = rect(wide, deep, center: [wide / 2, deep / 2], corner: 6 mm) }
  box = extrude(plan, tall)
  sketch room_plan on box.top {
    inner = rect(wide - 2 * wall, deep - 2 * wall, center: [wide / 2, deep / 2], corner: 3.5 mm)
    post = rect(10 mm, 10 mm, center: [7 mm, 7 mm])
    posts = repeat(post, at: [[0, 0], [wide - 14 mm, 0], [0, deep - 14 mm], [wide - 14 mm, deep - 14 mm]])
    room = inner - posts
  }
  // Hollows the box, and leaves a post in each corner for the lid's screws.
  room = cut(room_plan, depth: tall - wall)
  lid_taps = hole(box.top, at: [[7 mm, 7 mm], [wide - 7 mm, 7 mm], [7 mm, deep - 7 mm], [wide - 7 mm, deep - 7 mm]], thread: "M3", depth: 12 mm)
  // The circuit board's standoffs.
  board_holes = hole(box.bottom, at: [[20 mm, -10 mm], [168 mm, -10 mm], [20 mm, -86 mm], [168 mm, -86 mm]], d: 3.4 mm, depth: 4 mm)
  sketch usb_plan on box.front { opening = slot(from: [43.75 mm, 23.8 mm], to: [61.75 mm, 23.8 mm], width: 10 mm) }
  // Room for a USB-C plug in either of the module's sockets.
  usb_opening = cut(usb_plan, depth: 4 mm)
  // The STOP button, where a hand finds it.
  stop_hole = hole(box.front, at: [150 mm, 32 mm], d: 16.2 mm, depth: 4 mm)
  // Back panel, from the left as seen from the front: tunnel signal, bias.
  bnc_holes = hole(box.back, at: [[-25 mm, row], [-50 mm, row]], d: 12.9 mm, depth: 4 mm)
  sketch dsub_plan on box.back { opening = rect(20.6 mm, 11.4 mm, center: [-88 mm, row], corner: 2 mm) }
  // The nine-way socket for the scanner and slider drives.
  dsub_opening = cut(dsub_plan, depth: 4 mm)
  dsub_screws = hole(box.back, at: [[-75.5 mm, row], [-100.5 mm, row]], d: 3.2 mm, depth: 4 mm)
  preamp_hole = hole(box.back, at: [-125 mm, row], d: 12.2 mm, depth: 4 mm)
  // Low-voltage supply only.
  supply_hole = hole(box.back, at: [-158 mm, row], d: 15.2 mm, depth: 4 mm)
  supply_screws = hole(box.back, at: [[-146.85 mm, row], [-169.15 mm, row]], d: 3.2 mm, depth: 4 mm)
  frame corner = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("box_lid.part",'''
part "Box lid" {
  material "Aluminium casting alloy" (density: 2700 kg/m3)
  color "#c2c8ce"
  bought
  or made by machine, material "6061-T6"
  designation ""
  sketch plan on xy { outline = rect(188 mm, 120 mm, center: [94 mm, 60 mm], corner: 6 mm) }
  lid = extrude(plan, 4 mm)
  soft_rim = fillet(edges(lid.top, lid.sides), 1.5 mm)
  screws = hole(lid.top, at: [[7 mm, 7 mm], [181 mm, 7 mm], [7 mm, 113 mm], [181 mm, 113 mm]], d: 3.4 mm)
  sketch label_plan on lid.top {
    title = text("STM DRIVE", height: 8 mm, font: bold, at: [94 mm, 62 mm], align: center)
    note = text("LOW VOLTAGE ONLY", height: 5 mm, font: sans, at: [94 mm, 48 mm], align: center)
  }
  // Engraved, so nobody wires mains into it.
  label = cut(label_plan, depth: 0.3 mm)
  frame corner = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("box_foot.part",'''
part "Rubber foot" {
  material "Neoprene rubber" (density: 1250 kg/m3)
  color "#33383d"
  bought
  designation "Stick-on rubber foot 12 x 4"
  sketch plan on xy { disc = circle(d: 12 mm) }
  foot = extrude(plan, 4 mm, down: true, draft: 6 deg)
  frame top = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("standoff.part",'''
part "Board standoff" {
  material "360 brass"
  color "#d3b25a"
  bought
  designation "M3 x 8 hex standoff, female both ends"
  sketch plan on xy { outline = ngon(6, across: 5.5 mm) - circle(d: 3 mm) }
  // The thread is drawn at the screw's outer size.
  body = extrude(plan, 8 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("carrier_board.part",'''
part "Carrier board" {
  material "FR4" (density: 1850 kg/m3)
  color "#2f7a4e"
  made by "circuit board" as "Circuit board"
  or bought
  // The designed board, 160 x 88 mm, four copper layers. Parts are drawn as plain blocks.
  sketch plan on xy { outline = rect(160 mm, 88 mm, center: [94 mm, 48 mm], corner: 2 mm) }
  board = extrude(plan, 1.6 mm)
  screw_holes = hole(board.top, at: [[20 mm, 10 mm], [168 mm, 10 mm], [20 mm, 86 mm], [168 mm, 86 mm]], d: 3.4 mm)
  sketch converters_plan on board.top { converters_shape = rect(4.8 mm, 7 mm, center: [80 mm, 29 mm]) + rect(4.8 mm, 7 mm, center: [96 mm, 29 mm]) + rect(4.8 mm, 7 mm, center: [112 mm, 29 mm]) + rect(4.8 mm, 7 mm, center: [128 mm, 29 mm]) + rect(4.8 mm, 7 mm, center: [144 mm, 29 mm]) + rect(7 mm, 4.8 mm, center: [45 mm, 80 mm]) }
  converters = extrude(converters_plan, 1.2 mm)
  sketch small_parts_1_plan on board.top { small_parts_1_shape = rect(2.7 mm, 1.1 mm, center: [47 mm, 22.2 mm]) + rect(2.7 mm, 1.1 mm, center: [47 mm, 25 mm]) + rect(1.1 mm, 2.7 mm, center: [75.8 mm, 35 mm]) + rect(1.1 mm, 2.7 mm, center: [79.1 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [82.4 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [84.4 mm, 22.5 mm]) + rect(2.7 mm, 1.1 mm, center: [77.5 mm, 20.5 mm]) + rect(1.1 mm, 2.7 mm, center: [91.8 mm, 35 mm]) + rect(1.1 mm, 2.7 mm, center: [95.1 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [98.4 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [100.4 mm, 22.5 mm]) + rect(2.7 mm, 1.1 mm, center: [93.5 mm, 20.5 mm]) + rect(1.1 mm, 2.7 mm, center: [107.8 mm, 35 mm]) + rect(1.1 mm, 2.7 mm, center: [111.1 mm, 35.2 mm]) }
  small_parts_1 = extrude(small_parts_1_plan, 1.3 mm)
  sketch small_parts_2_plan on board.top { small_parts_2_shape = rect(1.1 mm, 2.7 mm, center: [114.4 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [116.4 mm, 22.5 mm]) + rect(2.7 mm, 1.1 mm, center: [109.5 mm, 20.5 mm]) + rect(1.1 mm, 2.7 mm, center: [123.8 mm, 35 mm]) + rect(1.1 mm, 2.7 mm, center: [127.1 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [130.4 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [132.4 mm, 22.5 mm]) + rect(2.7 mm, 1.1 mm, center: [125.5 mm, 20.5 mm]) + rect(1.1 mm, 2.7 mm, center: [139.8 mm, 35 mm]) + rect(1.1 mm, 2.7 mm, center: [143.1 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [146.4 mm, 35.2 mm]) + rect(1.1 mm, 2.7 mm, center: [148.4 mm, 22.5 mm]) + rect(2.7 mm, 1.1 mm, center: [141.5 mm, 20.5 mm]) + rect(2.7 mm, 1.1 mm, center: [38.2 mm, 85.5 mm]) }
  small_parts_2 = extrude(small_parts_2_plan, 1.3 mm)
  sketch small_parts_3_plan on board.top { small_parts_3_shape = rect(2.7 mm, 1.1 mm, center: [34.6 mm, 85.5 mm]) + rect(2.7 mm, 1.1 mm, center: [38.2 mm, 82.6 mm]) + rect(2.7 mm, 1.1 mm, center: [38.2 mm, 79.6 mm]) + rect(2.7 mm, 1.1 mm, center: [34.4 mm, 79.6 mm]) + rect(2.7 mm, 1.1 mm, center: [38.2 mm, 76.6 mm]) + rect(2.7 mm, 1.1 mm, center: [34 mm, 75 mm]) + rect(2.7 mm, 1.1 mm, center: [52 mm, 84 mm]) + rect(2.7 mm, 1.1 mm, center: [52 mm, 81.6 mm]) + rect(2.7 mm, 1.1 mm, center: [52 mm, 79.2 mm]) + rect(2.7 mm, 1.1 mm, center: [56 mm, 75 mm]) + rect(2.7 mm, 1.1 mm, center: [52 mm, 75 mm]) + rect(1.1 mm, 2.7 mm, center: [71 mm, 81 mm]) + rect(2.7 mm, 1.1 mm, center: [59 mm, 83 mm]) + rect(2.7 mm, 1.1 mm, center: [84 mm, 58.5 mm]) }
  small_parts_3 = extrude(small_parts_3_plan, 1.3 mm)
  sketch small_parts_4_plan on board.top { small_parts_4_shape = rect(2.7 mm, 1.1 mm, center: [84 mm, 56.3 mm]) + rect(2.7 mm, 1.1 mm, center: [84 mm, 53 mm]) + rect(2.7 mm, 1.1 mm, center: [84 mm, 50 mm]) + rect(2.7 mm, 1.1 mm, center: [84 mm, 47.8 mm]) + rect(2.7 mm, 1.1 mm, center: [100 mm, 53 mm]) + rect(2.7 mm, 1.1 mm, center: [107 mm, 70.6 mm]) + rect(2.7 mm, 1.1 mm, center: [107 mm, 68.2 mm]) + rect(2.7 mm, 1.1 mm, center: [111.4 mm, 70.6 mm]) + rect(2.7 mm, 1.1 mm, center: [111.4 mm, 68.2 mm]) + rect(2.7 mm, 1.1 mm, center: [107 mm, 57.4 mm]) + rect(2.7 mm, 1.1 mm, center: [107 mm, 59.8 mm]) + rect(2.7 mm, 1.1 mm, center: [111.4 mm, 57.4 mm]) + rect(2.7 mm, 1.1 mm, center: [111.4 mm, 59.8 mm]) + rect(2.7 mm, 1.1 mm, center: [133 mm, 57.4 mm]) }
  small_parts_4 = extrude(small_parts_4_plan, 1.3 mm)
  sketch small_parts_5_plan on board.top { small_parts_5_shape = rect(2.7 mm, 1.1 mm, center: [133 mm, 59.8 mm]) + rect(2.7 mm, 1.1 mm, center: [128.6 mm, 57.4 mm]) + rect(2.7 mm, 1.1 mm, center: [128.6 mm, 59.8 mm]) + rect(2.7 mm, 1.1 mm, center: [133 mm, 70.6 mm]) + rect(2.7 mm, 1.1 mm, center: [133 mm, 68.2 mm]) + rect(2.7 mm, 1.1 mm, center: [128.6 mm, 70.6 mm]) + rect(2.7 mm, 1.1 mm, center: [128.6 mm, 68.2 mm]) + rect(2.7 mm, 1.1 mm, center: [111.4 mm, 64 mm]) + rect(2.7 mm, 1.1 mm, center: [128.6 mm, 64 mm]) + rect(1.1 mm, 2.7 mm, center: [82 mm, 78 mm]) + rect(1.1 mm, 2.7 mm, center: [86.2 mm, 78 mm]) + rect(1.1 mm, 2.7 mm, center: [90.4 mm, 78 mm]) + rect(1.1 mm, 2.7 mm, center: [94.6 mm, 78 mm]) + rect(2.7 mm, 1.1 mm, center: [142.5 mm, 49.5 mm]) }
  small_parts_5 = extrude(small_parts_5_plan, 1.3 mm)
  sketch small_parts_6_plan on board.top { small_parts_6_shape = rect(2.7 mm, 1.1 mm, center: [157.5 mm, 53.5 mm]) + rect(2.7 mm, 1.1 mm, center: [57 mm, 87.5 mm]) + rect(2.7 mm, 1.1 mm, center: [57 mm, 85.2 mm]) + rect(2.7 mm, 1.1 mm, center: [142 mm, 12 mm]) + rect(2.7 mm, 1.1 mm, center: [142 mm, 9.5 mm]) }
  small_parts_6 = extrude(small_parts_6_plan, 1.3 mm)
  sketch fuses_plan on board.top { fuses_shape = rect(3.1 mm, 6.7 mm, center: [143 mm, 78 mm]) + rect(3.1 mm, 6.7 mm, center: [160 mm, 78 mm]) }
  fuses = extrude(fuses_plan, 1.4 mm)
  sketch amplifiers_plan on board.top { amplifiers_shape = rect(6.7 mm, 4.7 mm, center: [64 mm, 79 mm]) + rect(6.7 mm, 8.5 mm, center: [92 mm, 53 mm]) + rect(6.7 mm, 8.5 mm, center: [120 mm, 64 mm]) + rect(6.7 mm, 4.7 mm, center: [150 mm, 52 mm]) }
  amplifiers = extrude(amplifiers_plan, 1.75 mm)
  sketch capacitors_plan on board.top { capacitors_shape = rect(3.9 mm, 1.5 mm, center: [142 mm, 46.6 mm]) + rect(3.9 mm, 1.5 mm, center: [158 mm, 56.4 mm]) + rect(3.9 mm, 1.5 mm, center: [158 mm, 49.5 mm]) + rect(1.5 mm, 3.9 mm, center: [148.5 mm, 67 mm]) + rect(1.5 mm, 3.9 mm, center: [153 mm, 67 mm]) }
  capacitors = extrude(capacitors_plan, 1.8 mm)
  sketch diodes_plan on board.top { diodes_shape = rect(2.4 mm, 6.1 mm, center: [143 mm, 68.5 mm]) + rect(2.4 mm, 6.1 mm, center: [160 mm, 68.5 mm]) }
  diodes = extrude(diodes_plan, 2.4 mm)
  sketch pin_rows_plan on board.top { pin_rows_shape = rect(4.58 mm, 2.04 mm, center: [28.27 mm, 88 mm]) + rect(4.58 mm, 2.04 mm, center: [49.77 mm, 89.8 mm]) + rect(22.4 mm, 2.04 mm, center: [88.16 mm, 87 mm]) + rect(7.12 mm, 2.04 mm, center: [125.04 mm, 87 mm]) + rect(4.58 mm, 2.04 mm, center: [149.97 mm, 7.5 mm]) + rect(2.04 mm, 2.04 mm, center: [138 mm, 87 mm]) }
  pin_rows = extrude(pin_rows_plan, 8.5 mm)
  sketch supply_terminal_plan on board.top { supply_terminal_shape = rect(14.9 mm, 7.5 mm, center: [153.1 mm, 86.5 mm]) }
  supply_terminal = extrude(supply_terminal_plan, 10 mm)
  color converters "#33383d"
  color small_parts_1 "#c9b48a"
  color small_parts_2 "#c9b48a"
  color small_parts_3 "#c9b48a"
  color small_parts_4 "#c9b48a"
  color small_parts_5 "#c9b48a"
  color small_parts_6 "#c9b48a"
  color fuses "#d9a441"
  color amplifiers "#33383d"
  color capacitors "#c9b48a"
  color diodes "#33383d"
  color pin_rows "#33383d"
  color supply_terminal "#3f7fbf"
  frame corner = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("esp32_module.part",'''
part "ESP32-S3 module" {
  material "FR4" (density: 1850 kg/m3)
  color "#2b3f5c"
  bought
  designation "ESP32-S3-DevKitC-1 with header sockets"
  // Board and header positions from Espressif's drawing, version 1.1.
  sketch plan on xy(8.5 mm) { outline = rect(25.4 mm, 62.74 mm, center: [0, 31.37 mm]) + rect(18 mm, 8 mm, center: [0, 65 mm]) }
  board = extrude(plan, 1.6 mm)
  sketch header_plan on xy { rows = rect(2.5 mm, 55.9 mm, center: [-11.43 mm, 34.67 mm]) + rect(2.5 mm, 55.9 mm, center: [11.43 mm, 34.67 mm]) }
  // Sockets on the carrier board, so that the module can be swapped.
  headers = extrude(header_plan, 8.6 mm)
  sketch usb_plan on board.top { sockets = rect(9 mm, 7.4 mm, center: [-6.5 mm, 2.7 mm], corner: 0.5 mm) + rect(9 mm, 7.4 mm, center: [6.5 mm, 2.7 mm], corner: 0.5 mm) }
  usb = extrude(usb_plan, 3.2 mm)
  sketch can_plan on board.top { can = rect(18 mm, 20 mm, center: [0, 52 mm], corner: 0.5 mm) }
  radio_can = extrude(can_plan, 3.1 mm)
  color usb "#c5cad0"
  color radio_can "#c5cad0"
  color headers "#3a3f45"
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("bnc_socket.part",'''
part "BNC socket" {
  material "360 brass"
  color "#c9ced4"
  bought
  designation "BNC panel socket, insulated, 50 ohm"
  sketch half on xz { outline = polygon([[0, -14 mm], [2 mm, -14 mm], [2 mm, -9 mm], [6.3 mm, -9 mm], [6.3 mm, 0], [8 mm, 0], [8 mm, 2 mm], [4.8 mm, 2 mm], [4.8 mm, 14 mm], [4 mm, 14 mm], [4 mm, 4 mm], [1 mm, 4 mm], [1 mm, 12 mm], [0, 12 mm]]) }
  body = revolve(half, axis: y)
  sketch lug_plan on yz { lugs = circle(d: 2 mm, center: [0, 9 mm]) }
  // The two bayonet lugs.
  lugs = extrude(lug_plan, 11.4 mm, both: true)
  sketch clear_plan on xy(4 mm) { clear = circle(d: 8 mm) - circle(d: 2 mm) }
  bore = cut(clear_plan, depth: -10 mm)
  sketch nut_plan on xy(-2.5 mm) { nut = ngon(6, across: 15 mm) - circle(d: 12 mm) }
  // Tightens on the inside of the panel.
  nut = extrude(nut_plan, 2.5 mm, down: true)
  frame panel = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}'''.replace('sketch clear_plan on xy(4 mm)','sketch clear_plan on xy(20 mm)').replace("depth: -10 mm","depth: 16 mm"))
w("dsub_socket.part",'''
part "Nine-way D-sub socket" {
  material "1018 steel"
  color "#c3c8ce"
  bought
  designation "DE-9 socket, solder cup, with screwlocks"
  sketch flange_plan on xy { flange = rect(30.8 mm, 12.5 mm, corner: 1 mm) }
  flange = extrude(flange_plan, 0.8 mm)
  sketch shell_plan on flange.top { shell = polygon([[-8.2 mm, -3.95 mm], [8.2 mm, -3.95 mm], [9.6 mm, 3.95 mm], [-9.6 mm, 3.95 mm]], corner: 2 mm) }
  shell = extrude(shell_plan, 6 mm)
  sketch back_plan on xy { back = rect(19.6 mm, 10.4 mm, corner: 1.8 mm) }
  back = extrude(back_plan, 10 mm, down: true)
  pins_top = hole(shell.end, at: row(from: [-5.54 mm, 1.42 mm], to: [5.54 mm, 1.42 mm], count: 5), d: 1.1 mm, depth: 5 mm)
  pins_low = hole(shell.end, at: row(from: [-4.16 mm, -1.42 mm], to: [4.16 mm, -1.42 mm], count: 4), d: 1.1 mm, depth: 5 mm)
  sketch lock_plan on flange.top { locks = repeat(ngon(6, across: 4.8 mm), at: [[-12.5 mm, 0], [12.5 mm, 0]]) }
  locks = extrude(lock_plan, 5 mm)
  sketch stud_plan on xy { studs = repeat(circle(d: 2.8 mm), at: [[-12.5 mm, 0], [12.5 mm, 0]]) }
  studs = extrude(stud_plan, 6 mm, down: true)
  color shell.end "#3a3f45"
  frame panel = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("round_socket.part",'''
part "Round panel socket" {
  material "360 brass"
  color "#bfc5cb"
  bought
  designation "GX12 panel socket, 4-pin"
  param body_d = 12 mm in 10..16 mm "Body diameter"
  param pins: count = 4 in 3..7 "Pins"
  sketch flange_plan on xy { flange = circle(d: body_d + 3 mm) }
  flange = extrude(flange_plan, 2 mm)
  sketch front_plan on flange.top { ring = circle(d: body_d - 0.5 mm) }
  front = extrude(front_plan, 6 mm)
  mouth = hole(front.end, at: [0, 0], d: body_d - 3 mm, depth: 5 mm)
  sketch pin_plan on mouth.floor { pin_dots = spin(circle(d: 1.2 mm, center: [2.6 mm, 0]), count: pins) }
  pin_dots = extrude(pin_plan, 4 mm)
  sketch back_plan on xy { back = circle(d: body_d) }
  back = extrude(back_plan, 12 mm, down: true)
  sketch nut_plan on xy(-2.5 mm) { nut = ngon(6, across: body_d + 3 mm) }
  nut = extrude(nut_plan, 2.5 mm, down: true)
  color mouth.floor "#3a3f45"
  frame panel = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("din_socket.part",'''
part "Supply socket" {
  material "1018 steel"
  color "#c3c8ce"
  bought
  designation "DIN 5-pin 180 degree panel socket"
  sketch flange_plan on xy { flange = slot(from: [-11.15 mm, 0], to: [11.15 mm, 0], width: 7 mm) + circle(d: 18 mm) }
  flange = extrude(flange_plan, 1 mm)
  sketch back_plan on xy { back = circle(d: 15 mm) }
  back = extrude(back_plan, 14 mm, down: true)
  pins = hole(flange.top, at: ring(center: [0, 0], d: 7.5 mm, count: 5, start: 0 deg), d: 1.6 mm, depth: 8 mm)
  ear_holes = hole(flange.top, at: [[-11.15 mm, 0], [11.15 mm, 0]], d: 3.2 mm)
  frame panel = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("panel_nut.part",'''
part "M3 nut" {
  material "304 stainless"
  color "#b9bec4"
  bought
  designation "ISO 4032 M3 A2"
  sketch plan on xy { outline = ngon(6, across: 5.5 mm) - circle(d: 3 mm) }
  nut = extrude(plan, 2.4 mm)
  frame foot = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')
w("stop_button.part",'''
part "STOP button" {
  material "ABS"
  color "#c8372d"
  bought
  designation "16 mm push button, red, momentary"
  sketch half on xz { outline = polygon([[0, -22 mm], [7.8 mm, -22 mm], [7.8 mm, 0], [9.5 mm, 0], [9.5 mm, 2 mm], [6.5 mm, 2 mm], [6.5 mm, 6 mm], [0, 6 mm]]) }
  body = revolve(half, axis: y)
  sketch nut_plan on xy(-2.5 mm) { nut = circle(d: 19 mm) }
  nut = extrude(nut_plan, 3 mm, down: true)
  frame panel = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}''')

w("top_plate.part",'''
part "Top plate with saddle holes" {
  material "6061-T6"
  color "#aeb4ba"
  made by saw then drill then thread
  // Drawn where it sits in the microscope: top face at zero height.
  sketch plan on xy { outline = rect(200 mm, 200 mm) }
  plate = extrude(plan, 10 mm, down: true)
  // The two new M3 holes for the cable saddle, tapped right through.
  saddle_taps = hole(plate.top, at: [[-43 mm, -9.5 mm], [-43 mm, 9.5 mm]], thread: "M3")
}''')
w("preamp_board.part",'''
part "Preamp board" {
  material "FR4" (density: 1850 kg/m3)
  color "#2e7d4f"
  made by "circuit board" as "Circuit board"
  // Drawn where it sits in the microscope. The parts face the lid.
  sketch plan on yz(-17 mm) { outline = rect(28 mm, 17 mm, center: [0, 19 mm]) - repeat(circle(d: 2.2 mm), at: [[-12 mm, 12.5 mm], [12 mm, 12.5 mm], [-12 mm, 25.5 mm], [12 mm, 25.5 mm]]) }
  board = extrude(plan, 1 mm)
  sketch small_parts_plan on yz(-17 mm) { small_parts_shape = rect(2.7 mm, 1.1 mm, center: [6 mm, 25 mm]) + rect(1.1 mm, 2.7 mm, center: [9.4 mm, 19.1 mm]) + rect(1.1 mm, 2.7 mm, center: [-7.9 mm, 17.3 mm]) + rect(2.7 mm, 1.1 mm, center: [-7 mm, 25.1 mm]) + rect(2.7 mm, 1.1 mm, center: [-1.5 mm, 15.2 mm]) }
  small_parts = extrude(small_parts_plan, 1.3 mm, down: true)
  sketch amplifiers_plan on yz(-17 mm) { amplifiers_shape = rect(4.7 mm, 6.7 mm, center: [1.4 mm, 19.8 mm]) }
  amplifiers = extrude(amplifiers_plan, 1.75 mm, down: true)
  sketch capacitors_plan on yz(-17 mm) { capacitors_shape = rect(1.5 mm, 3.9 mm, center: [-4.6 mm, 20.5 mm]) + rect(1.5 mm, 3.9 mm, center: [6.8 mm, 19.1 mm]) + rect(1.5 mm, 3.9 mm, center: [-10.4 mm, 19.1 mm]) }
  capacitors = extrude(capacitors_plan, 1.8 mm, down: true)
  color small_parts "#c9b48a"
  color amplifiers "#33383d"
  color capacitors "#c9b48a"
}''')
w("slider_bed.part",'''
part "Slider bed" {
  material "304 stainless"
  color "#c77d3b"
  bought
  designation ""
  sketch plan on xy(8 mm) { outline = rect(15 mm, 7 mm, center: [17.1 mm, 0]) }
  bed = extrude(plan, 2 mm)
  // Hole spacing 5 mm and thread depth 2 mm at most, from IKO's catalog.
  taps = hole(bed.bottom, at: [[14.6 mm, 0], [19.6 mm, 0]], thread: "M2")
}''')
w("slider_carriage.part",'''
part "Slider carriage" {
  material "304 stainless"
  color "#c77d3b"
  bought
  designation "Miniature slider BSP715, 9 mm stroke"
  sketch plan on xy(10 mm) { outline = rect(15 mm, 7 mm, center: [14.6 mm, 0]) }
  carriage = extrude(plan, 2 mm)
  // Hole spacing 5 mm and thread depth 1 mm at most, from IKO's catalog.
  taps = hole(carriage.top, at: [[12.1 mm, 0], [17.1 mm, 0]], thread: "M2")
}''')
# ---------- assemblies
class A:
    def __init__(s,t): s.t=t; s.u=[]; s.j=[]; s.f=[]; s.n=0; s.rec=[]
    def add(s,name,file,places,args="",note="",overlap="",off=(0,0,0)):
        """places: list of (origin,z,x)"""
        k=len(places); s.u.append(f'  use {name} = part("{file}.part"{args}{f", copies: {k}" if k>1 else ""})')
        fr=s.frame[file] if file in s.frame else "foot"
        for i,(o,z,x) in enumerate(places):
            o=[round(a+b,4) for a,b in zip(o,off)]
            q=f"[{i}]" if k>1 else ""; s.n+=1
            s.j.append(f'  frame {name}_at_{i} = place(origin: [{", ".join(f"{c:g} mm" for c in o)}], z: {list(z)}, x: {list(x)})')
            s.j.append(f'  joint {name}_joint_{i} = fixed({name}_at_{i}, {name}{q}.{fr}, same_way: true)')
        s.rec.append(dict(name=name,file=file+".part",size=args.strip(", "),count=k,positions=[dict(origin=[round(a+b,4) for a,b in zip(p[0],off)],z=list(p[1]),x=list(p[2])) for p in places],note=note,intended_overlap=overlap))
    frame=dict(socket_screw="seat",small_washer="seat",slot_nut="face",profile_30="base",corner_bracket="corner",box_body="corner",box_lid="corner",box_foot="top",carrier_board="corner",bnc_socket="panel",dsub_socket="panel",round_socket="panel",din_socket="panel",stop_button="panel")
    def text(s,head="",tail=""): return f'assembly "{s.t}" {{\n'+head+"\n".join(s.u+s.j+s.f)+"\n"+tail+"}"
def M(d,l): return ", "+{2:"d: 2 mm, head_d: 3.8 mm, hex: 1.5 mm",3:"d: 3 mm, head_d: 5.5 mm, hex: 2.5 mm",6:"d: 6 mm, head_d: 10 mm, hex: 5 mm"}[d]+f", length: {l} mm"
X,Y,Z=(1,0,0),(0,1,0),(0,0,1); nX,nY,nZ=(-1,0,0),(0,-1,0),(0,0,-1)
def new(a):
    S="socket_screw"; tap=lambda b,h:f"thread in {b}'s tapped hole (drawn at tap-drill size), {h}"
    a.add("base_screws",S,[((x,y,3.3),nZ,X) for x in(-19.5,-12.5) for y in(-17.5,17.5)],M(3,8),"Base to scanner block, from below",tap("Scanner block","z 6..11.3, 5.3 deep, hole to z 13"))
    a.add("slider_washers","small_washer",[((x,0,5.7),Z,X) for x in(14.6,19.6)],"","Under the base's web, in the pocket")
    a.add("slider_screws",S,[((x,0,5.7),nZ,X) for x in(14.6,19.6)],M(2,4),"Base to slider bed, from below",tap("Slider bed","z 8..9.7; the bed is drawn with no holes"))
    a.add("table_screws",S,[((x,0,14),Z,X) for x in(12.1,17.1)],M(2,3),"Sample table to slider carriage, moves with the gap",tap("Slider carriage","z 11..12; the carriage is drawn with no holes"))
    a.add("preamp_screws",S,[((-17,y,z),nX,Y) for y in(-12,12) for z in(12.5,25.5)],M(2,5),"Preamp board to scanner block",tap("Scanner block","x -16..-12, 4 deep, hole to x -11"))
    a.add("carrier_screws",S,[((-6.6,y,z),X,Y) for y in(-9,9) for z in(9.5,26.5)],M(2,6),"Scanner carrier to scanner block",tap("Scanner block","x -12.6..-9.6, 3 deep, hole to x -14"))
    a.add("lid_screws",S,[((-24,y,z),nX,Y) for y in(-17.5,17.5) for z in(17,28)],M(2,6),"Preamp lid to scanner block",tap("Scanner block","x -22..-18, 4 deep, hole to x -16"))
    a.add("terminal_spacers","terminal_spacer",[((x,-14.5,6),Z,X) for x in(8,18)],"","Same part as stm/printing/terminal_spacer.stl, which the old assembly left out")
    a.add("terminal_screws",S,[((x,-14.5,9.6),Z,X) for x in(8,18)],M(2,8),"Terminal board to base",tap("Base","z 1.6..6, 4.4 deep, hole to z 1"))
    a.add("ground_washer","small_washer",[((24,-19,6),Z,X)],"","Stands in for the solder tag")
    a.add("ground_screw",S,[((24,-19,6.3),Z,X)],M(2,4),"Ground stud on the base",tap("Base","z 2.3..6, 3.7 deep, hole to z 1"))
    br=[]
    for sx in(-1,1):
        for sy in(-1,1):
            for z,d in((-115,1),(210,-1)):
                br+=[((sx*200,sy*215,z),(0,0,d),(-sx,0,0)),((sx*215,sy*200,z),(0,0,d),(0,-sy,0))]
    for sx in(-1,1):
        for q in(-1,1):
            for s in(-1,1): br.append(((sx*200,q*135+15*s,225),(0,s,0),(-sx,0,0)))
    a.add("brackets","corner_bracket",br,"","Two for each rail end's post joint side; 16 at the posts, 8 at the crossbars")
    scr=[];nut=[]
    pt=lambda o,x,z,u,v:tuple(o[i]+u*x[i]+v*z[i] for i in range(3))
    for o,z,x in br:
        scr+=[(pt(o,x,z,17,4),z,x),(pt(o,x,z,4,17),x,z)]
        nut+=[(pt(o,x,z,17,0),z,cross(x,z)),(pt(o,x,z,0,17),x,cross(z,x))]
    # nut: its Y (length) must run along the slot. foot slot runs along bracket x, wall slot along bracket z (post) or, at crossbars, along the rail
    n2=[]
    for i,(o,z,x) in enumerate(br):
        cb=i>=16
        n2.append((nut[2*i][0],z,cross(x,z)))                 # y = z cross x = +-bracket x
        ax=z                                                    # wall slot direction for posts: along Z of world = bracket z
        n2.append((nut[2*i+1][0],x,cross(ax,x)))
    a.add("bracket_screws",S,scr,M(6,12),"M6 x 12 in every bracket leg","8 mm into the slot. No overlap with the slotted profile; overlaps the solid 30 x 30 bars of stm-assembly.sc by design")
    a.add("bracket_nuts","slot_nut",n2,", d: 6 mm","Slot nuts behind every bracket screw","sits inside the profile's slot, so it overlaps only the solid stand-in bars")
    a.add("catch_blocks","catch_block",[((x,y,-145),Z,X) for x in(-95,95) for y in(-95,95)],"","On the bench under the tray")
    a.add("catch_pads","catch_pad",[((x,y,-127),Z,X) for x in(-95,95) for y in(-95,95)],"","Glued on the blocks. 5 mm below the tray")
    sad=[(-43,0,0),(-215,0,-115)]
    a.add("cable_saddles","cable_saddle",[(o,Z,X) for o in sad],"","First on the top plate, second on the left bottom rail")
    a.add("plate_saddle_screws",S,[((-43,y,5),Z,X) for y in(-9.5,9.5)],M(3,12),"Saddle to top plate","needs two NEW M3 tapped holes in Isolation plate 3 at (-43, -9.5) and (-43, 9.5), tapped through (see top_plate.step); overlaps the undrilled plate z -7..0")
    a.add("rail_saddle_screws",S,[((-215,y,-110),Z,X) for y in(-9.5,9.5)],M(3,12),"Saddle to rail","7 mm into the slot; overlaps the solid stand-in rail")
    a.add("rail_saddle_nuts","slot_nut",[((-215,y,-115),Z,X) for y in(-9.5,9.5)],", d: 3 mm","M3 slot nuts","inside the slot; overlaps the solid stand-in rail")
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def box(a,o=(0,0,0)):
    S="socket_screw"; q=dict(off=o); c4=[(20,10),(168,10),(20,86),(168,86)]; l4=[(7,7),(181,7),(7,113),(181,113)]
    a.add("box_body","box_body",[((0,0,0),Z,X)],"","Bought box, drilled by hand",**q)
    a.add("box_lid","box_lid",[((0,0,52),Z,X)],"","Bought with the box",**q)
    a.add("box_lid_screws",S,[((x,y,56),Z,X) for x,y in l4],M(3,12),"Lid screws","thread in Electronics box's corner posts, 8 deep of 12",**q)
    a.add("box_feet","box_foot",[((x,y,0),Z,X) for x,y in((14,24),(174,24),(14,100),(174,100))],"","Stick-on feet",**q)
    a.add("board_standoffs","standoff",[((x,y,2.5),Z,X) for x,y in c4],"","Under the carrier board",**q)
    a.add("standoff_low_screws",S,[((x,y,0),nZ,X) for x,y in c4],M(3,6),"Through the box floor",**q)
    a.add("standoff_top_screws",S,[((x,y,12.1),Z,X) for x,y in c4],M(3,5),"Through the board",**q)
    a.add("carrier","carrier_board",[((0,0,10.5),Z,X)],"","The designed board, with its parts as blocks",**q)
    a.add("controller","esp32_module",[((52.75,4,12.1),Z,X)],"","USB sockets face the front opening",**q)
    a.add("signal_sockets","bnc_socket",[((x,120,32),Y,nX) for x in(25,50)],"","Tunnel signal, then bias",**q)
    a.add("scanner_socket","dsub_socket",[((88,120,32),Y,nX)],"","Four quadrants and slider drive",**q)
    a.add("preamp_socket","round_socket",[((125,120,32),Y,nX)],"","Preamp power, 4-pin",**q)
    a.add("supply_socket","din_socket",[((158,120,32),Y,nX)],"","+-15 V and 5 V in, low voltage",**q)
    a.add("supply_screws",S,[((x,121,32),Y,nX) for x in(146.85,169.15)],M(3,10),"Supply socket's screws",**q)
    a.add("supply_nuts","panel_nut",[((x,117.5,32),nY,X) for x in(146.85,169.15)],"","Inside the panel",**q)
    a.add("stop","stop_button",[((150,0,32),nY,X)],"","To ESP32 pin 16 and ground",**q)
def prof(a):
    L=[]
    for sx in(-1,1):
        for sy in(-1,1): L.append(((sx*215,sy*215,-145),Z,X))
    a.add("frame_posts","profile_30",L,", length: 385 mm")
    r=[]
    for z in(-130,225):
        for q in(-1,1): r+=[((-200,q*215,z),X,Y),((q*215,-200,z),Y,Z)]
    for q in(-1,1): r.append(((-200,q*135,225),X,Y))
    a.add("frame_bars","profile_30",r,", length: 400 mm")
n=A("Microscope with its remaining parts"); prof(n); keep=len(n.rec); new(n); box(n,(260,-60,-141))
frames=["frame_post","frame_post_47","frame_post_51","frame_post_55","frame_rail"]+[f"frame_rail_{i}" for i in range(57,64)]+["frame_crossbar","frame_crossbar_65"]
head='''  // The microscope as already modelled, for reference. Its solid frame bars are swapped for slotted ones below.
  use microscope = assembly("microscope.step", without: ['''+", ".join(frames)+'''], replace: [preamp_board: part("preamp_board.part"), isolation_plate_37: part("top_plate.part"), slider_bed: part("slider_bed.part"), slider_carriage: part("slider_carriage.part")])
  joint microscope_at = fixed(world, microscope.world, same_way: true)
'''
fits='''  fit t1 = threaded(base_screws, microscope.scanner_block)
  fit t2 = threaded(slider_screws, microscope.slider_bed)
  fit t3 = threaded(table_screws, microscope.slider_carriage)
  fit t4 = threaded(preamp_screws, microscope.scanner_block)
  fit t5 = threaded(carrier_screws, microscope.scanner_block)
  fit t6 = threaded(lid_screws, microscope.scanner_block)
  fit t7 = threaded(terminal_screws, microscope.base)
  fit t8 = threaded(ground_screw, microscope.base)
  fit t9 = threaded(plate_saddle_screws, microscope.isolation_plate_37)
'''
w("main.asm",n.text(head,fits+"  fit t10 = threaded(box_lid_screws, box_body)\n"))
m=A("New parts only"); new(m); box(m,(260,-60,-141)); w("new_parts.asm",m.text("",""))
json.dump(m.rec,open(sys.argv[1]+"/rec.json","w"),indent=1)
