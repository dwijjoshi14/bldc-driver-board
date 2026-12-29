# Fabrication package validation

- Copper layers in PCB file: 6 (B.Cu, F.Cu, In1.Cu, In2.Cu, In3.Cu, In4.Cu)
- Footprints in PCB file: 98
- Named nets in PCB file: 65
- Gerber top copper (F_Cu): present
- Gerber inner copper 1 (GND plane) (In1_Cu): present
- Gerber inner copper 2 (signal) (In2_Cu): present
- Gerber inner copper 3 (+24V plane) (In3_Cu): present
- Gerber inner copper 4 (GND plane) (In4_Cu): present
- Gerber bottom copper (B_Cu): present
- Gerber top solder mask (F_Mask): present
- Gerber bottom solder mask (B_Mask): present
- Gerber top silkscreen (F_Silkscreen): present
- Gerber bottom silkscreen (B_Silkscreen): present
- Gerber top paste (F_Paste): present
- Gerber bottom paste (B_Paste): present
- Gerber board outline (Edge_Cuts): present
- Drill file: bldc-driver-board.drl
- Gerber zip entries: 30, loose files: 30, match: True
- docs/bom.csv: 59 data rows, header ['Reference', 'Qty', 'Value', 'MPN']
- docs/pick_place.csv: 82 data rows, header ['Ref', 'Val', 'Package', 'PosX']
- docs/schematic.pdf: 293566 bytes
- docs/schematic.png: 464562 bytes
- docs/render_top.png: 209944 bytes
- docs/render_bottom.png: 139272 bytes

PASS: six layer rev B fabrication package is complete and consistent.
