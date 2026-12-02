// GPL-3.0-or-later. BOTW exact 1.6.0 UI-thread native Eat wrapper.
// The original helper already validates player, world, selected item and native UI.
// Snapshot the game's own food preview, release preview mode, then call original
// Eat. Do not compute healing or write any player life, stamina or inventory value.
.text
.global wild_eat_refresh
wild_eat_refresh:
 stp x29,x30,[sp,#-48]!
 mov x29,sp
 stp x19,x20,[sp,#16]
 str x21,[sp,#32]
 mov x19,x0
 adrp x8,heart_root
 ldr x20,[x8,:lo12:heart_root]
 cbz x20,refuse
 ldr x8,[x20]
 adrp x9,heart_vtable
 add x9,x9,:lo12:heart_vtable
 cmp x8,x9
 b.ne refuse
 ldrb w8,[x20,#0x4a]
 cbnz w8,refuse
 // Verified snapshot entry in this exact game. Refuse an overlapping modification.
 adrp x21,heart_snapshot
 add x21,x21,:lo12:heart_snapshot
 ldr w8,[x21]
 mov w9,#0x2808
 movk w9,#0x3941,lsl #16
 cmp w8,w9
 b.ne refuse
 mov x0,x20
 blr x21
 ldrb w8,[x20,#0x4a]
 cbz w8,refuse
 // Restore the original World mode; these are UI preview flags, never health.
 strb wzr,[x20,#0x4a]
 ldr w8,[x20,#0x50]
 cmp w8,#1
 b.lt refuse
 cmp w8,#120
 b.gt refuse
 mov x0,x19
 bl original_native_eat
refuse:
 ldr x21,[sp,#32]
 ldp x19,x20,[sp,#16]
 ldp x29,x30,[sp],#48
 ret
