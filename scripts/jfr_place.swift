import AppKit
let im = NSImage(size:NSSize(width:500,height:100))
im.lockFocus()
let s=NSShadow()
s.shadowColor=NSColor.black
s.shadowBlurRadius=5
s.shadowOffset=NSSize(width:1,height:-1)
(CommandLine.arguments[1] as NSString).draw(at:NSPoint(x:12,y:48),withAttributes:[.font:NSFont(name:"Baskerville-Italic",size:39)!, .foregroundColor:NSColor(red:1,green:0.96,blue:0.84,alpha:1),.shadow:s])
(CommandLine.arguments[2] as NSString).draw(at:NSPoint(x:13,y:10),withAttributes:[.font:NSFont(name:"Baskerville-Italic",size:27)!, .foregroundColor:NSColor(red:1,green:0.94,blue:0.81,alpha:1),.shadow:s])
im.unlockFocus()
try! NSBitmapImageRep(data:im.tiffRepresentation!)!.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:CommandLine.arguments[3]))
