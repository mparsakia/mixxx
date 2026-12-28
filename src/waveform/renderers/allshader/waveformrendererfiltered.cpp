#include "waveform/renderers/allshader/waveformrendererfiltered.h"

#include <QDomNode>
#include <algorithm>
#include <array>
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
                rgb);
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

// Draws one solid bar per fixed slice of the track, instead of one line per pixel.
void WaveformRendererFiltered::addBars(const WaveformData* data,
        int visualFramesSize,
        double firstVisualFrame,
        double visualFramesPerPixel,
        float halfBreadth,
        float heightFactor,
        const float (&bandGain)[3],
        const QVector3D (&rgb)[3]) {
    // The slices are whole numbers of visual frames counted from the start of the
    // track, so a bar keeps its height while it scrolls. Rounding the slice to
    // quarter-octave steps keeps the grid stable while the tempo is nudged.
    const double targetFrames = math_max(1.0, m_barPitch * visualFramesPerPixel);
    const int framesPerBar = math_max(1,
            static_cast<int>(std::lround(
                    std::exp2(std::round(std::log2(targetFrames) * 4.0) / 4.0))));
    const double pixelsPerBar = framesPerBar / visualFramesPerPixel;
    const float barWidth = static_cast<float>(pixelsPerBar * m_barWidth / m_barPitch);

    const double length = m_pWaveformRenderer->getLength();
    const int firstBar = math_max(0, static_cast<int>(std::floor(firstVisualFrame / framesPerBar)));
    const int lastBar = math_min((visualFramesSize - 1) / framesPerBar,
            static_cast<int>(std::ceil(
                    (firstVisualFrame + length * visualFramesPerPixel) / framesPerBar)));
    const int numBars = math_max(0, lastBar - firstBar + 1);

    constexpr int kNumVerticesPerRectangle = 6;
    constexpr float kMinHalfHeight = 1.5f;
    geometry().setDrawingMode(Geometry::DrawingMode::Triangles);
    geometry().allocate(kNumVerticesPerRectangle * numBars * 3);
    markDirtyGeometry();
    RGBVertexUpdater vertexUpdater{geometry().vertexDataAs<Geometry::RGBColoredPoint2D>()};

    const double devicePixelRatio = m_pWaveformRenderer->getDevicePixelRatio();
    for (int bar = firstBar; bar <= lastBar; ++bar) {
        std::array<float, 3> peak{};
        const int stop = math_min((bar + 1) * framesPerBar, visualFramesSize) * 2;
        for (int i = bar * framesPerBar * 2; i < stop; ++i) {
            peak[0] = math_max(peak[0], static_cast<float>(data[i].filtered.low));
            peak[1] = math_max(peak[1], static_cast<float>(data[i].filtered.mid));
            peak[2] = math_max(peak[2], static_cast<float>(data[i].filtered.high));
        }
        for (int band = 0; band < 3; ++band) {
            peak[band] = math_max(kMinHalfHeight, heightFactor * peak[band] * bandGain[band]);
        }

        // Tallest band first, so that a shorter band is never hidden behind it.
        std::array<int, 3> order{0, 1, 2};
        std::stable_sort(order.begin(), order.end(), [&peak](int a, int b) {
            return peak[a] > peak[b];
        });

        // Snap to device pixels, so that all bars are equally wide and sharp.
        const double x = static_cast<double>(bar) * framesPerBar - firstVisualFrame;
        const float left = static_cast<float>(
                std::round(x / visualFramesPerPixel * devicePixelRatio) / devicePixelRatio);
        const float width = static_cast<float>(
                math_max(1.0, std::round(barWidth * devicePixelRatio)) / devicePixelRatio);
        for (const int band : order) {
            vertexUpdater.addRectangle({left, halfBreadth - peak[band]},
                    {left + width, halfBreadth + peak[band]},
                    rgb[band]);
        }
    }

    markDirtyMaterial();
}

} // namespace allshader
