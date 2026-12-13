import Foundation
import AppKit
import CoreGraphics

struct Chapter: Codable {
    let index: Int
    let total: Int
    let start: Double
    let duration: Double
    let title: String
}

let args = CommandLine.arguments
func argVal(_ key: String, default def: String = "") -> String {
    if let i = args.firstIndex(of: key), i + 1 < args.count {
        return args[i + 1]
    }
    return def
}

let pcmPath = argVal("--pcm")
let chaptersPath = argVal("--chapters")
let fps = Double(argVal("--fps", default: "24")) ?? 24.0
let sampleRate = Double(argVal("--sr", default: "22050")) ?? 22050.0
let maxSec = Double(argVal("--max-sec", default: "0")) ?? 0.0

let chaptersData = try! Data(contentsOf: URL(fileURLWithPath: chaptersPath))
let chapters = try! JSONDecoder().decode([Chapter].self, from: chaptersData)

let pcmData = try! Data(contentsOf: URL(fileURLWithPath: pcmPath))
let sampleCount = pcmData.count / 2
let totalAudioSec = Double(sampleCount) / sampleRate
let renderSec = (maxSec > 0 && maxSec < totalAudioSec) ? maxSec : totalAudioSec
let totalFrames = Int(ceil(renderSec * fps))

// Right-side HUD strip: 680 x 220 (overlaid at x=1155, y=350 on 1920x1080)
let hudW = 680
let hudH = 220
let bytesPerRow = hudW * 4
let byteCount = bytesPerRow * hudH

let cs = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(
    data: nil, width: hudW, height: hudH,
    bitsPerComponent: 8, bytesPerRow: bytesPerRow, space: cs,
    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
)!
let rawBuf = ctx.data!
let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)

let titleFont = NSFont(name: "Baskerville-Italic", size: 54)
    ?? NSFont(name: "Georgia-Italic", size: 50)
    ?? NSFont.systemFont(ofSize: 50, weight: .light)

func cleanDisplayTitle(_ raw: String) -> String {
    // Strip parenthetical non-Latin subtitle for cohesive editorial italic serif display
    if let range = raw.range(of: #"\s*\([^)]*\)\s*$"#, options: .regularExpression) {
        return String(raw[..<range.lowerBound]).trimmingCharacters(in: .whitespaces)
    }
    return raw
}

let creamBase = argVal("--ink") == "dark" ? NSColor(red: 0.045, green: 0.19, blue: 0.23, alpha: 1.0) : NSColor(red: 0.96, green: 0.94, blue: 0.90, alpha: 1.0)
let displayTitles = chapters.map { cleanDisplayTitle($0.title) }

// Waveform curve parameters (matches sample's delicate ~260px horizontal organic wave)
let numPts = 48
let waveW: CGFloat = 264.0
let waveStartX = (CGFloat(hudW) - waveW) / 2.0
let waveBaseY: CGFloat = 68.0
let maxAmp: CGFloat = 26.0

// Precompute smooth Hann^2 envelope so edges taper flat to a crisp hairline
var envelope = [Double](repeating: 0.0, count: numPts)
for i in 0..<numPts {
    let u = Double(i) / Double(numPts - 1)
    let s = sin(Double.pi * u)
    envelope[i] = s * s * s
}

var smoothWave = [Double](repeating: 0.0, count: numPts)
var smoothRMS: Double = 0.0

// Compute smooth fade opacity [0..1] for the active chapter at time t
func chapterOpacity(t: Double, chIdx: Int) -> Double {
    let ch = chapters[chIdx]
    let fadeInStart: Double = (chIdx == 0) ? 3.8 : (ch.start + 0.2)
    let fadeInEnd: Double = fadeInStart + 1.2

    let nextStart: Double = (chIdx + 1 < chapters.count) ? chapters[chIdx + 1].start : totalAudioSec
    let fadeOutStart: Double = nextStart - 1.4
    let fadeOutEnd: Double = nextStart - 0.2

    if t < fadeInStart || t > fadeOutEnd { return 0.0 }
    if t < fadeInEnd {
        let p = (t - fadeInStart) / (fadeInEnd - fadeInStart)
        return p * p * (3.0 - 2.0 * p) // smoothstep
    }
    if t > fadeOutStart {
        let p = (fadeOutEnd - t) / (fadeOutEnd - fadeOutStart)
        return p * p * (3.0 - 2.0 * p)
    }
    return 1.0
}

let stdoutFD = FileHandle.standardOutput.fileDescriptor
var currentChIdx = 0

pcmData.withUnsafeBytes { rawPtr in
    let int16Ptr = rawPtr.bindMemory(to: Int16.self)

    for frame in 0..<totalFrames {
        let t = Double(frame) / fps

        while currentChIdx + 1 < chapters.count && t >= chapters[currentChIdx + 1].start {
            currentChIdx += 1
        }

        let alpha = chapterOpacity(t: t, chIdx: currentChIdx)
        ctx.clear(CGRect(x: 0, y: 0, width: hudW, height: hudH))

        if alpha > 0.005 {
            // Compute local audio energy + low-frequency organic wave from PCM window (~80ms)
            let winSamples = 1764 // 80ms at 22050Hz
            let centerSample = Int(t * sampleRate)
            let startSample = centerSample - winSamples / 2

            var sumSq: Double = 0.0
            for k in stride(from: 0, to: winSamples, by: 4) {
                let idx = startSample + k
                if idx >= 0 && idx < sampleCount {
                    let v = Double(int16Ptr[idx]) / 32768.0
                    sumSq += v * v
                }
            }
            let rms = sqrt(sumSq / Double(winSamples / 4))
            smoothRMS = smoothRMS * 0.80 + rms * 0.20

            // Build smooth multi-harmonic organic wave modulated by real audio bands
            let strideStep = max(1, winSamples / numPts)
            var rawPts = [Double](repeating: 0.0, count: numPts)
            for i in 0..<numPts {
                var acc: Double = 0.0
                var cnt = 0
                let baseIdx = startSample + i * strideStep
                for j in 0..<strideStep {
                    let idx = baseIdx + j
                    if idx >= 0 && idx < sampleCount {
                        acc += Double(int16Ptr[idx]) / 32768.0
                        cnt += 1
                    }
                }
                rawPts[i] = cnt > 0 ? (acc / Double(cnt)) : 0.0
            }

            // Spatial smoothing (2 passes of 5-tap blur) so the curve looks like silky hand-drawn ink
            for _ in 0..<2 {
                var tmp = rawPts
                for i in 2..<(numPts - 2) {
                    tmp[i] = (rawPts[i - 2] + 2.0 * rawPts[i - 1] + 3.0 * rawPts[i] + 2.0 * rawPts[i + 1] + rawPts[i + 2]) / 9.0
                }
                rawPts = tmp
            }

            // Temporal smoothing + gentle breathing modulation
            let gain = min(1.35, 0.35 + smoothRMS * 5.2)
            for i in 0..<numPts {
                let u = Double(i) / Double(numPts - 1)
                let organic = rawPts[i] * 2.8 + sin(u * 14.0 - t * 3.2) * (0.06 + smoothRMS * 0.65)
                let target = max(-1.0, min(1.0, organic * gain)) * envelope[i]
                smoothWave[i] = smoothWave[i] * 0.68 + target * 0.32
            }

            // Draw Title (Baskerville-Italic centered)
            NSGraphicsContext.current = nsCtx
            let tAttr: [NSAttributedString.Key: Any] = [
                .font: titleFont,
                .foregroundColor: creamBase.withAlphaComponent(0.95 * alpha),
                .kern: 0.8
            ]
            let tStr = NSAttributedString(string: displayTitles[currentChIdx], attributes: tAttr)
            let tSize = tStr.size()
            tStr.draw(at: CGPoint(x: (CGFloat(hudW) - tSize.width) / 2.0, y: 112.0))

            // Draw single delicate continuous white waveform curve (Catmull-Rom / quadratic smooth path)
            let path = CGMutablePath()
            var pts: [CGPoint] = []
            pts.reserveCapacity(numPts)
            for i in 0..<numPts {
                let x = waveStartX + (CGFloat(i) / CGFloat(numPts - 1)) * waveW
                let y = waveBaseY + CGFloat(smoothWave[i]) * maxAmp
                pts.append(CGPoint(x: x, y: y))
            }
            path.move(to: pts[0])
            for i in 1..<(numPts - 1) {
                let mid = CGPoint(x: (pts[i].x + pts[i + 1].x) * 0.5, y: (pts[i].y + pts[i + 1].y) * 0.5)
                path.addQuadCurve(to: mid, control: pts[i])
            }
            path.addLine(to: pts[numPts - 1])

            ctx.saveGState()
            ctx.addPath(path)
            ctx.setStrokeColor(creamBase.withAlphaComponent(0.86 * alpha).cgColor)
            ctx.setLineWidth(1.8)
            ctx.setLineCap(.round)
            ctx.setLineJoin(.round)
            ctx.strokePath()
            ctx.restoreGState()
        }

        // Write raw RGBA frame to stdout
        var written = 0
        while written < byteCount {
            let n = write(stdoutFD, rawBuf.advanced(by: written), byteCount - written)
            if n <= 0 { exit(0) }
            written += n
        }
    }
}
