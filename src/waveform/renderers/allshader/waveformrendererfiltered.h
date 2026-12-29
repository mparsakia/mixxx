#pragma once

#include <QVector3D>
#include <vector>

#include "rendergraph/geometrynode.h"
#include "track/beats.h"
#include "util/class.h"
#include "waveform/renderers/allshader/waveformrenderersignalbase.h"

struct WaveformData;

namespace allshader {
class WaveformRendererFiltered;
} // namespace allshader

class allshader::WaveformRendererFiltered final
        : public allshader::WaveformRendererSignalBase,
          public rendergraph::GeometryNode {
  public:
    explicit WaveformRendererFiltered(WaveformWidgetRenderer* waveformWidget,
            bool rgbStacked,
            ::WaveformRendererSignalBase::Options options);

    // Pure virtual from WaveformRendererSignalBase, not used
    void onSetup(const QDomNode& node) override;

    // Virtuals for rendergraph::Node
    void preprocess() override;

  private:
    const bool m_bRgbStacked;
    // Bar mode, enabled by a skin that sets <BarPitch>. Both are in logical pixels.
    float m_barPitch{0.f};
    float m_barWidth{0.f};
    // Stacked bars, enabled by a skin that sets <BarStackBackground>. The bars between the
    // beats are blended with this color.
    bool m_stackBars{false};
    QVector3D m_stackBackground;
    // Positions are in visual frames.
    struct Bar {
        double start;
        double length;
        bool onBeat;
        // Highest and root mean square level of the loudest band.
        float peak;
        float sustained;
        // The same per band. Without the EQ for stacked bars, which apply it when drawing.
        float bandPeak[3]{};
        float bandSustained[3]{};
        // Level of the left and the right channel, relative to bandSustained.
        float channel[2][3]{};
        // Height of the bands in a stacked bar. The unit is arbitrary.
        float extent[3]{};
    };
    std::vector<Bar> m_bars;
    bool preprocessInner();
    void addBars(const WaveformData* data,
            int visualFramesSize,
            double firstVisualFrame,
            double visualFramesPerPixel,
            float halfBreadth,
            float heightFactor,
            const float (&bandGain)[3],
            const QVector3D (&bandColor)[3],
            const mixxx::BeatsPointer& pBeats);

    DISALLOW_COPY_AND_ASSIGN(WaveformRendererFiltered);
};
