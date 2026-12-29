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
    m_stackBars = background.isValid();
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

// Draws one solid bar per slice of the track, instead of one line per pixel.
//
// Every beat is cut into the same number of slices, so a bar starts exactly on each
// beat. That bar gets the low color and the bars up to the next beat get the mid color.
// Decks that are in sync therefore show their beat bars in the same column.
// Without a beatgrid the slices have a fixed length and all bars get the
// low color.
//
// Stacked bars show the bands and the channels: left goes up from the center and right goes
// down, each with low at the center, then mid, then high. A band shrinks with its EQ, so a
// killed band disappears. Bars between the beats are paler.
//
// Mastered music is loud throughout, so bars that show the plain peak are almost equally
// high. The height is therefore stretched relative to the loudest bar nearby. It uses the
// peak and the sustained level, because a kick is strong in both, while a click has only
// the first and a pad only the second.
void WaveformRendererFiltered::addBars(const WaveformData* data,
        int visualFramesSize,
        double firstVisualFrame,
        double visualFramesPerPixel,
        float halfBreadth,
        float heightFactor,
        const float (&bandGain)[3],
        const QVector3D (&bandColor)[3],
        const mixxx::BeatsPointer& pBeats) {
    // Number of bars on each side that a bar is compared with. At the default zoom these
    // are four beats.
    constexpr int kNeighborBars = 16;
    const double targetFrames = math_max(1.0, m_barPitch * visualFramesPerPixel);
    // Bars outside of the view are needed for the comparison. Otherwise the height of a
    // bar would change while it scrolls in. No slice is longer than twice the target.
    // Stacked bars need twice as many, because they are compared in two steps.
    const double margin = kNeighborBars * (m_stackBars ? 4 : 2) * targetFrames;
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
                m_bars.push_back({sliceStart, sliceLength, startsOnBeat && i == 0, 0.f, 0.f});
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

    for (Bar& bar : m_bars) {
        float peak[3]{};
        float energy[3]{};
        float channelEnergy[2][3]{};
        const int first = math_max(0, static_cast<int>(std::lround(bar.start)));
        const int stop = math_min(visualFramesSize,
                math_max(first + 1, static_cast<int>(std::lround(bar.start + bar.length))));
        for (int i = first; i < stop; ++i) {
            const auto& left = data[i * 2].filtered;
            const auto& right = data[i * 2 + 1].filtered;
            const float level[3]{
                    static_cast<float>(math_max(left.low, right.low)),
                    static_cast<float>(math_max(left.mid, right.mid)),
                    static_cast<float>(math_max(left.high, right.high))};
            for (int band = 0; band < 3; ++band) {
                peak[band] = math_max(peak[band], level[band]);
                energy[band] += level[band] * level[band];
            }
            const float channelLevel[2][3]{
                    {static_cast<float>(left.low),
                            static_cast<float>(left.mid),
                            static_cast<float>(left.high)},
                    {static_cast<float>(right.low),
                            static_cast<float>(right.mid),
                            static_cast<float>(right.high)}};
            for (int channel = 0; channel < 2; ++channel) {
                for (int band = 0; band < 3; ++band) {
                    channelEnergy[channel][band] +=
                            channelLevel[channel][band] * channelLevel[channel][band];
                }
            }
        }
        for (int band = 0; band < 3; ++band) {
            const float gain = m_stackBars ? 1.f : bandGain[band];
            bar.bandPeak[band] = peak[band] * gain;
            bar.bandSustained[band] =
                    std::sqrt(energy[band] / math_max(1, stop - first)) * gain;
            bar.peak = math_max(bar.peak, bar.bandPeak[band]);
            bar.sustained = math_max(bar.sustained, bar.bandSustained[band]);
            for (int channel = 0; channel < 2; ++channel) {
                bar.channel[channel][band] = energy[band] > 0.f
                        ? std::sqrt(channelEnergy[channel][band] / energy[band])
                        : 0.f;
            }
        }
    }

    constexpr int kNumVerticesPerRectangle = 6;
    constexpr float kMinHalfHeight = 1.5f;
    constexpr float kContrast = 1.2f;
    const int numBars = static_cast<int>(m_bars.size());

    // Each band is compared with itself, because highs are too quiet to be visible next to
    // the bass. The boost limits this, so that a nearly silent band stays small.
    for (int n = 0; m_stackBars && n < numBars; ++n) {
        constexpr float kBoost[3]{1.f, 2.f, 4.f};
        // Size of the bands relative to each other.
        constexpr float kExtent[3]{0.42f, 0.34f, 0.2f};
        float loudestPeak[3]{};
        float loudestSustained[3]{};
        const int lastNeighbor = math_min(numBars - 1, n + kNeighborBars);
        for (int k = math_max(0, n - kNeighborBars); k <= lastNeighbor; ++k) {
            for (int band = 0; band < 3; ++band) {
                loudestPeak[band] = math_max(loudestPeak[band], m_bars[k].bandPeak[band]);
                loudestSustained[band] =
                        math_max(loudestSustained[band], m_bars[k].bandSustained[band]);
            }
        }
        const float loudestBand =
                math_max3(loudestSustained[0], loudestSustained[1], loudestSustained[2]);
        Bar& bar = m_bars[n];
        for (int band = 0; band < 3; ++band) {
            if (loudestPeak[band] > 0.f && loudestSustained[band] > 0.f) {
                const float relative = bar.bandPeak[band] / loudestPeak[band] *
                        (bar.bandSustained[band] / loudestSustained[band]);
                bar.extent[band] = kExtent[band] * std::pow(relative, kContrast) *
                        math_min(1.f, loudestSustained[band] / loudestBand * kBoost[band]);
            }
        }
    }

    geometry().setDrawingMode(Geometry::DrawingMode::Triangles);
    geometry().allocate(kNumVerticesPerRectangle * static_cast<int>(m_bars.size()) *
            (m_stackBars ? 6 : 1));
    markDirtyGeometry();
    RGBVertexUpdater vertexUpdater{geometry().vertexDataAs<Geometry::RGBColoredPoint2D>()};

    const double devicePixelRatio = m_pWaveformRenderer->getDevicePixelRatio();
    for (int n = 0; n < numBars; ++n) {
        const Bar& bar = m_bars[n];
        float loudestPeak = 0.f;
        float loudestSustained = 0.f;
        float highestStack = 0.f;
        const int lastNeighbor = math_min(numBars - 1, n + kNeighborBars);
        for (int k = math_max(0, n - kNeighborBars); k <= lastNeighbor; ++k) {
            loudestPeak = math_max(loudestPeak, m_bars[k].peak);
            loudestSustained = math_max(loudestSustained, m_bars[k].sustained);
            const float(&neighbor)[3] = m_bars[k].extent;
            highestStack = math_max(highestStack, neighbor[0] + neighbor[1] + neighbor[2]);
        }
        float height = kMinHalfHeight;
        if (loudestPeak > 0.f && loudestSustained > 0.f) {
            const float relative =
                    bar.peak / loudestPeak * (bar.sustained / loudestSustained);
            height = math_max(height,
                    heightFactor * loudestPeak * std::pow(relative, kContrast));
        }

        // Snap to device pixels, so that all bars are equally wide and sharp.
        const double x = (bar.start - firstVisualFrame) / visualFramesPerPixel;
        const double barWidth =
                bar.length / visualFramesPerPixel * m_barWidth / m_barPitch;
        const float left = static_cast<float>(
                std::round(x * devicePixelRatio) / devicePixelRatio);
        const float width = static_cast<float>(
                math_max(1.0, std::round(barWidth * devicePixelRatio)) / devicePixelRatio);
        if (!m_stackBars) {
            vertexUpdater.addRectangle({left, halfBreadth - height},
                    {left + width, halfBreadth + height},
                    bandColor[bar.onBeat ? 0 : 1]);
            continue;
        }

        // The highest stack nearby fills the channel. The EQ does not count for that, so that
        // the other bands keep their size when one is turned down.
        constexpr float kFullHeight = 0.94f;
        constexpr float kOffBeatStrength = 0.62f;
        const float scale = highestStack > 0.f
                ? kFullHeight * math_min(halfBreadth, heightFactor * loudestPeak) / highestStack
                : 0.f;
        float extent[3];
        QVector3D color[3];
        for (int band = 0; band < 3; ++band) {
            extent[band] = bar.extent[band] * scale * bandGain[band];
            color[band] = bar.onBeat
                    ? bandColor[band]
                    : bandColor[band] * kOffBeatStrength +
                            m_stackBackground * (1.f - kOffBeatStrength);
        }
        const float right = left + width;
        for (int channel = 0; channel < 2; ++channel) {
            const float direction = channel == 0 ? -1.f : 1.f;
            float inner = halfBreadth;
            for (int band = 0; band < 3; ++band) {
                const float outer =
                        inner + direction * extent[band] * bar.channel[channel][band];
                vertexUpdater.addRectangle({left, math_min(inner, outer)},
                        {right, math_max(inner, outer)},
                        color[band]);
                inner = outer;
            }
        }
    }

    markDirtyMaterial();
}

} // namespace allshader
