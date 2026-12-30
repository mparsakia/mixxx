#include "waveform/renderers/allshader/waveformrendererfiltered.h"

#include <QColor>
#include <QDomNode>
#include <algorithm>
#include <cmath>

#include "rendergraph/material/rgbmaterial.h"
#include "rendergraph/vertexupdaters/rgbvertexupdater.h"
#include "track/track.h"
#include "util/math.h"
#include "waveform/renderers/waveformwidgetrenderer.h"
#include "waveform/waveform.h"

using namespace rendergraph;

namespace allshader {

WaveformRendererFiltered::WaveformRendererFiltered(
        WaveformWidgetRenderer* waveformWidget,
        bool bRgbStacked,
        ::WaveformRendererSignalBase::Options options)
        : WaveformRendererSignalBase(waveformWidget, options),
          m_bRgbStacked(bRgbStacked) {
    initForRectangles<RGBMaterial>(0);
    setUsePreprocess(true);
}

void WaveformRendererFiltered::onSetup(const QDomNode& node) {
    const float pitch = node.firstChildElement(QStringLiteral("BarPitch")).text().toFloat();
    const float width = node.firstChildElement(QStringLiteral("BarWidth")).text().toFloat();
    m_barPitch = pitch >= 2.f ? pitch : 0.f;
    m_barWidth = width > 0.f ? math_min(width, m_barPitch) : m_barPitch * 0.6f;
    const QColor background(
            node.firstChildElement(QStringLiteral("BarStackBackground")).text().trimmed());
    m_stackBackground = QVector3D(static_cast<float>(background.redF()),
            static_cast<float>(background.greenF()),
            static_cast<float>(background.blueF()));
}

void WaveformRendererFiltered::preprocess() {
    if (!preprocessInner()) {
        if (geometry().vertexCount() != 0) {
            geometry().allocate(0);
            markDirtyGeometry();
        }
    }
}

bool WaveformRendererFiltered::preprocessInner() {
    TrackPointer pTrack = m_pWaveformRenderer->getTrackInfo();

    if (!pTrack) {
        return false;
    }

    ConstWaveformPointer waveform = pTrack->getWaveform();
    if (waveform.isNull()) {
        return false;
    }

    const int dataSize = waveform->getDataSize();
    if (dataSize <= 1) {
        return false;
    }

    const WaveformData* data = waveform->data();
    if (data == nullptr) {
        return false;
    }
#ifdef __STEM__
    auto stemInfo = pTrack->getStemInfo();
    // If this track is a stem track, skip the rendering
    if (!stemInfo.isEmpty() && waveform->hasStem() && !m_ignoreStem) {
        return false;
    }
#endif

    const qreal devicePixelRatio = m_pWaveformRenderer->getDevicePixelRatio();
    const int length = static_cast<int>(m_pWaveformRenderer->getLength());
    const int pixelLength = static_cast<int>(m_pWaveformRenderer->getLength() * devicePixelRatio);
    const qreal invDevicePixelRatio = 1.0 / devicePixelRatio;
    const qreal halfPixelSize = 0.5 / devicePixelRatio;

    // See waveformrenderersimple.cpp for a detailed explanation of the frame and index calculation
    const int visualFramesSize = dataSize / 2;
    const double firstVisualFrame =
            m_pWaveformRenderer->getFirstDisplayedPosition() * visualFramesSize;
    const double lastVisualFrame =
            m_pWaveformRenderer->getLastDisplayedPosition() * visualFramesSize;

    // Represents the # of visual frames per horizontal pixel.
    const double visualIncrementPerPixel =
            (lastVisualFrame - firstVisualFrame) / static_cast<double>(pixelLength);
    if (visualIncrementPerPixel == 0.0) {
        return false;
    }

    // Per-band gain from the EQ knobs.
    float allGain(1.0);
    float bandGain[3] = {1.0, 1.0, 1.0};
    getGains(&allGain, &bandGain[0], &bandGain[1], &bandGain[2]);

    const float breadth = static_cast<float>(m_pWaveformRenderer->getBreadth());
    const float halfBreadth = breadth / 2.0f;

    const float heightFactor = allGain * halfBreadth / m_maxValue;

    QVector3D rgb[3];
    if (m_bRgbStacked) {
        rgb[0] = QVector3D(static_cast<float>(m_rgbLowColor_r),
                static_cast<float>(m_rgbLowColor_g),
                static_cast<float>(m_rgbLowColor_b));
        rgb[1] = QVector3D(static_cast<float>(m_rgbMidColor_r),
                static_cast<float>(m_rgbMidColor_g),
                static_cast<float>(m_rgbMidColor_b));
        rgb[2] = QVector3D(static_cast<float>(m_rgbHighColor_r),
                static_cast<float>(m_rgbHighColor_g),
                static_cast<float>(m_rgbHighColor_b));
    } else {
        rgb[0] = QVector3D(static_cast<float>(m_lowColor_r),
                static_cast<float>(m_lowColor_g),
                static_cast<float>(m_lowColor_b));
        rgb[1] = QVector3D(static_cast<float>(m_midColor_r),
                static_cast<float>(m_midColor_g),
                static_cast<float>(m_midColor_b));
        rgb[2] = QVector3D(static_cast<float>(m_highColor_r),
                static_cast<float>(m_highColor_g),
                static_cast<float>(m_highColor_b));
    }

    if (m_barPitch > 0.f) {
        updateReference(waveform);
        addBars(data,
                visualFramesSize,
                firstVisualFrame,
                visualIncrementPerPixel * devicePixelRatio,
                halfBreadth,
                heightFactor,
                bandGain,
                rgb,
                pTrack->getBeats());
        return true;
    }

    // Effective visual frame for x
    double xVisualFrame = qRound(firstVisualFrame / visualIncrementPerPixel) *
            visualIncrementPerPixel;

    const int numVerticesPerLine = 6; // 2 triangles

    // low, mid, high + horizontal axis
    int reserved = numVerticesPerLine * (pixelLength * 3 + 1);

    geometry().setDrawingMode(Geometry::DrawingMode::Triangles);
    geometry().allocate(reserved);
    markDirtyGeometry();

    RGBVertexUpdater axisVertexUpdater{geometry().vertexDataAs<Geometry::RGBColoredPoint2D>()};
    axisVertexUpdater.addRectangle({0.f,
                                           halfBreadth - 0.5f},
            {static_cast<float>(length),
                    halfBreadth + 0.5f},
            {static_cast<float>(m_axesColor_r),
                    static_cast<float>(m_axesColor_g),
                    static_cast<float>(m_axesColor_b)});

    RGBVertexUpdater vertexUpdater[3]{
            {geometry().vertexDataAs<Geometry::RGBColoredPoint2D>() +
                    numVerticesPerLine},
            {geometry().vertexDataAs<Geometry::RGBColoredPoint2D>() +
                    numVerticesPerLine * (1 + pixelLength)},
            {geometry().vertexDataAs<Geometry::RGBColoredPoint2D>() +
                    numVerticesPerLine * (1 + pixelLength * 2)}};
    const double maxSamplingRange = visualIncrementPerPixel / 2.0;

    for (int pos = 0; pos < pixelLength; ++pos) {
        const int visualFrameStart = std::lround(xVisualFrame - maxSamplingRange);
        const int visualFrameStop = std::lround(xVisualFrame + maxSamplingRange);

        const int visualIndexStart = std::max(visualFrameStart * 2, 0);
        const int visualIndexStop =
                std::min(std::max(visualFrameStop, visualFrameStart + 1) * 2, dataSize - 1);

        const qreal rPos = pos * invDevicePixelRatio;

        // 3 bands, 2 channels
        float max[3][2]{};
        uchar u8max[3][2]{};
        for (int chn = 0; chn < 2; chn++) {
            for (int i = visualIndexStart + chn; i < visualIndexStop + chn; i += 2) {
                const WaveformData& waveformData = data[i];

                u8max[0][chn] = math_max(u8max[0][chn], waveformData.filtered.low);
                u8max[1][chn] = math_max(u8max[1][chn], waveformData.filtered.mid);
                u8max[2][chn] = math_max(u8max[2][chn], waveformData.filtered.high);
            }
            // Cast to float
            max[0][chn] = static_cast<float>(u8max[0][chn]);
            max[1][chn] = static_cast<float>(u8max[1][chn]);
            max[2][chn] = static_cast<float>(u8max[2][chn]);
        }

        // TODO: this can be optimized by using one geometrynode per band
        // + one for the horizontal axis, and uniform color materials,
        // instead of passing constant color as vertex.

        for (int bandIndex = 0; bandIndex < 3; bandIndex++) {
            max[bandIndex][0] *= bandGain[bandIndex];
            max[bandIndex][1] *= bandGain[bandIndex];

            vertexUpdater[bandIndex].addRectangle(
                    {static_cast<float>(rPos - halfPixelSize),
                            halfBreadth - heightFactor * max[bandIndex][0]},
                    {static_cast<float>(rPos + halfPixelSize),
                            halfBreadth + heightFactor * max[bandIndex][1]},
                    {rgb[bandIndex]});
        }

        xVisualFrame += visualIncrementPerPixel;
    }

    DEBUG_ASSERT(reserved ==
            vertexUpdater[0].index() + vertexUpdater[1].index() +
                    vertexUpdater[2].index() +
                    numVerticesPerLine); // all lines on the three channels and
                                         // the axis

    markDirtyMaterial();

    return true;
}

WaveformRendererFiltered::Level WaveformRendererFiltered::measure(
        const WaveformData* data, int first, int stop) {
    Level level;
    float energy[3]{};
    float channelEnergy[2][3]{};
    for (int i = first; i < stop; ++i) {
        for (int band = 0; band < 3; ++band) {
            float loudest = 0.f;
            for (int channel = 0; channel < 2; ++channel) {
                const auto& filtered = data[i * 2 + channel].filtered;
                const float value = static_cast<float>(
                        band == 0 ? filtered.low : (band == 1 ? filtered.mid : filtered.high));
                channelEnergy[channel][band] += value * value;
                loudest = math_max(loudest, value);
            }
            energy[band] += loudest * loudest;
            level.peak[band] = math_max(level.peak[band], loudest);
        }
    }
    for (int band = 0; band < 3; ++band) {
        level.sustained[band] = std::sqrt(energy[band] / math_max(1, stop - first));
        for (int channel = 0; energy[band] > 0.f && channel < 2; ++channel) {
            level.channel[channel][band] =
                    std::sqrt(channelEnergy[channel][band] / energy[band]);
        }
    }
    return level;
}

// Measures the whole track once. While the track is analyzed this repeats every few percent.
void WaveformRendererFiltered::updateReference(const ConstWaveformPointer& pWaveform) {
    const int dataSize = pWaveform->getDataSize();
    const int completion = pWaveform->getCompletion();
    if (m_reference.pWaveform == pWaveform &&
            (completion == m_reference.completion ||
                    (completion < dataSize - 2 &&
                            completion - m_reference.completion < dataSize / 50))) {
        return;
    }
    m_reference = {};
    m_reference.pWaveform = pWaveform;
    m_reference.completion = completion;

    // The analyzer stores 441 frames per second. This is about the length of a sixteenth note.
    constexpr int kSliceFrames = 53;
    std::vector<Level> levels;
    const int visualFramesSize = dataSize / 2;
    levels.reserve(visualFramesSize / kSliceFrames + 1);
    for (int first = 0; first + kSliceFrames <= visualFramesSize; first += kSliceFrames) {
        const Level level = measure(pWaveform->data(), first, first + kSliceFrames);
        // Silence and parts that are not analyzed yet say nothing about the track.
        if (std::max({level.peak[0], level.peak[1], level.peak[2]}) > 0.f) {
            levels.push_back(level);
        }
    }
    if (levels.empty()) {
        return;
    }
    // A percentile instead of the maximum, so that one loud hit does not shrink the track.
    std::vector<float> values(levels.size());
    const auto loudPart = [&](const auto& valueOf) {
        std::transform(levels.cbegin(), levels.cend(), values.begin(), valueOf);
        const auto it = values.begin() + static_cast<int>((values.size() - 1) * 0.98);
        std::nth_element(values.begin(), it, values.end());
        return *it;
    };
    for (int band = 0; band < 3; ++band) {
        m_reference.peak[band] =
                loudPart([band](const Level& level) { return level.peak[band]; });
        m_reference.sustained[band] =
                loudPart([band](const Level& level) { return level.sustained[band]; });
    }
    m_reference.stack = loudPart([this](const Level& level) {
        float extent[3];
        return bandExtents(level, extent);
    });
}

// Calculates how far each band reaches in a stacked bar, and returns the sum. The unit is
// arbitrary.
//
// Each band is compared with itself, because highs are too quiet to be visible next to the
// bass. The boost limits this, so that a nearly silent band stays small. The height uses the
// peak and the sustained level, because a kick is strong in both, while a click has only the
// first and a pad only the second.
float WaveformRendererFiltered::bandExtents(const Level& level, float (&extent)[3]) const {
    constexpr float kBoost[3]{1.f, 2.f, 4.f};
    // Size of the bands relative to each other.
    constexpr float kExtent[3]{0.42f, 0.34f, 0.2f};
    constexpr float kContrast = 1.0f;
    const float loudestBand = std::max({m_reference.sustained[0],
            m_reference.sustained[1],
            m_reference.sustained[2]});
    float sum = 0.f;
    for (int band = 0; band < 3; ++band) {
        extent[band] = 0.f;
        if (m_reference.peak[band] > 0.f && m_reference.sustained[band] > 0.f) {
            const float relative = math_min(1.f, level.peak[band] / m_reference.peak[band]) *
                    math_min(1.f, level.sustained[band] / m_reference.sustained[band]);
            extent[band] = kExtent[band] * std::pow(relative, kContrast) *
                    math_min(1.f, m_reference.sustained[band] / loudestBand * kBoost[band]);
        }
        sum += extent[band];
    }
    return sum;
}

// Draws one solid bar per slice of the track, instead of one line per pixel.
//
// Every beat is cut into the same number of slices, so a bar starts exactly on each beat.
// Decks that are in sync therefore show their beat bars in the same column. The bars between
// the beats are paler. Without a beatgrid the slices have a fixed length and all bars look
// the same.
//
// The bars show the bands and the channels: left goes up from the center and right goes
// down, each with low at the center, then mid, then high. A band shrinks with its EQ, so a
// killed band disappears.
void WaveformRendererFiltered::addBars(const WaveformData* data,
        int visualFramesSize,
        double firstVisualFrame,
        double visualFramesPerPixel,
        float halfBreadth,
        float heightFactor,
        const float (&bandGain)[3],
        const QVector3D (&bandColor)[3],
        const mixxx::BeatsPointer& pBeats) {
    const double targetFrames = math_max(1.0, m_barPitch * visualFramesPerPixel);
    // No slice is longer than twice the target.
    const double margin = 2 * targetFrames;
    const double firstNeededFrame = firstVisualFrame - margin;
    const double lastNeededFrame = firstVisualFrame +
            m_pWaveformRenderer->getLength() * visualFramesPerPixel + margin;
    const double trackSamples = m_pWaveformRenderer->getTrackSamples();

    m_bars.clear();
    const auto addSlices = [&](double start, double end, int count, bool startsOnBeat) {
        const double sliceLength = (end - start) / count;
        for (int i = 0; i < count; ++i) {
            const double sliceStart = start + i * sliceLength;
            if (sliceStart + sliceLength > math_max(0.0, firstNeededFrame) &&
                    sliceStart < math_min(lastNeededFrame,
                                         static_cast<double>(visualFramesSize))) {
                m_bars.push_back({sliceStart, sliceLength, startsOnBeat && i == 0});
            }
        }
    };

    if (pBeats && trackSamples > 0.0) {
        const double samplesPerVisualFrame = trackSamples / visualFramesSize;
        auto it = pBeats->iteratorFrom(mixxx::audio::FramePos::fromEngineSamplePos(
                math_max(0.0, firstNeededFrame) * samplesPerVisualFrame));
        if (it != pBeats->cbegin() && it != pBeats->cend()) {
            --it; // the beat that the left edge is in
        }
        while (it != pBeats->cend()) {
            const double start = it->toEngineSamplePos() / samplesPerVisualFrame;
            ++it;
            if (it == pBeats->cend() || start >= lastNeededFrame || start >= visualFramesSize) {
                break;
            }
            const double end = it->toEngineSamplePos() / samplesPerVisualFrame;
            if (end <= start) {
                break;
            }
            // Halving steps only, so that bars also fall on the half and quarter beats.
            // The bias keeps the switch between two steps away from common tempos at the
            // default zoom, where decks a few BPM apart would get different bar widths.
            constexpr int kMaxHalvings = 5;
            constexpr double kBias = 0.25;
            const int halvings = math_clamp(
                    static_cast<int>(std::lround(
                            std::log2((end - start) / targetFrames) - kBias)),
                    0,
                    kMaxHalvings);
            addSlices(start, end, 1 << halvings, true);
        }
    } else {
        // Whole numbers of visual frames counted from the start of the track, so that a
        // bar keeps its height while it scrolls. Quarter-octave steps keep the slices
        // stable while the tempo is nudged.
        const double framesPerBar = math_max(1.0,
                std::round(std::exp2(std::round(std::log2(targetFrames) * 4.0) / 4.0)));
        const double firstStart = math_max(0.0, std::floor(firstNeededFrame / framesPerBar)) *
                framesPerBar;
        const double end = math_min(lastNeededFrame, static_cast<double>(visualFramesSize));
        for (double start = firstStart; start < end; start += framesPerBar) {
            addSlices(start, start + framesPerBar, 1, true);
        }
    }

    constexpr int kNumVerticesPerRectangle = 6;
    constexpr int kNumRectanglesPerBar = 6;
    geometry().setDrawingMode(Geometry::DrawingMode::Triangles);
    geometry().allocate(kNumVerticesPerRectangle * kNumRectanglesPerBar *
            static_cast<int>(m_bars.size()));
    markDirtyGeometry();
    RGBVertexUpdater vertexUpdater{geometry().vertexDataAs<Geometry::RGBColoredPoint2D>()};

    // The loud parts of the track fill the lane. The EQ does not count for that, so that the
    // other bands keep their size when one is turned down.
    constexpr float kFullHeight = 0.94f;
    constexpr float kOffBeatStrength = 0.62f;
    const float loudestPeak = std::max(
            {m_reference.peak[0], m_reference.peak[1], m_reference.peak[2]});
    const float fullHeight = kFullHeight * math_min(halfBreadth, heightFactor * loudestPeak);
    const double devicePixelRatio = m_pWaveformRenderer->getDevicePixelRatio();
    for (const Bar& bar : m_bars) {
        const int first = math_max(0, static_cast<int>(std::lround(bar.start)));
        const int stop = math_min(visualFramesSize,
                math_max(first + 1, static_cast<int>(std::lround(bar.start + bar.length))));
        const Level level = measure(data, first, stop);
        float extent[3];
        // A bar above the reference ends at the full height.
        const float stack = math_max(m_reference.stack, bandExtents(level, extent));
        const float scale = stack > 0.f ? fullHeight / stack : 0.f;

        // Snap to device pixels, so that all bars are equally wide and sharp.
        const double x = (bar.start - firstVisualFrame) / visualFramesPerPixel;
        const double barWidth =
                bar.length / visualFramesPerPixel * m_barWidth / m_barPitch;
        const float left = static_cast<float>(
                std::round(x * devicePixelRatio) / devicePixelRatio);
        const float right = left +
                static_cast<float>(math_max(1.0, std::round(barWidth * devicePixelRatio)) /
                        devicePixelRatio);
        for (int channel = 0; channel < 2; ++channel) {
            const float direction = channel == 0 ? -1.f : 1.f;
            float inner = halfBreadth;
            for (int band = 0; band < 3; ++band) {
                const float outer = inner +
                        direction * extent[band] * scale * bandGain[band] *
                                level.channel[channel][band];
                vertexUpdater.addRectangle({left, math_min(inner, outer)},
                        {right, math_max(inner, outer)},
                        bar.onBeat ? bandColor[band]
                                   : bandColor[band] * kOffBeatStrength +
                                        m_stackBackground * (1.f - kOffBeatStrength));
                inner = outer;
            }
        }
    }

    markDirtyMaterial();
}

} // namespace allshader
