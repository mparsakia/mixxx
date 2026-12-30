#pragma once

#include <QVector3D>
#include <vector>

#include "rendergraph/geometrynode.h"
#include "track/beats.h"
#include "util/class.h"
#include "waveform/renderers/allshader/waveformrenderersignalbase.h"
#include "waveform/waveform.h"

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
    // The bars between the beats are blended with this color, <BarStackBackground>.
    QVector3D m_stackBackground;
    // Highest and root mean square level of the bands in a slice of the track.
    struct Level {
        float peak[3]{};
        float sustained[3]{};
        // Level of the left and the right channel, relative to sustained.
        float channel[2][3]{};
    };
    // Positions are in visual frames.
    struct Bar {
        double start;
        double length;
        bool onBeat;
    };
    // The loud parts of the whole track. All bars are compared with this, so that the same
    // level has the same height everywhere in the track.
    struct Reference {
        ConstWaveformPointer pWaveform;
        int completion{0};
        float peak[3]{};
        float sustained[3]{};
        float stack{0.f};
    };
    std::vector<Bar> m_bars;
    Reference m_reference;
    bool preprocessInner();
    void updateReference(const ConstWaveformPointer& pWaveform);
    static Level measure(const WaveformData* data, int first, int stop);
    float bandExtents(const Level& level, float (&extent)[3]) const;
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
