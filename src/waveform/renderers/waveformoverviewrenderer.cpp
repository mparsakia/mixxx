#include "waveformoverviewrenderer.h"

#include <QPainter>
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <vector>

#include "util/math.h"
#include "util/timer.h"
#include "waveform/renderers/waveformsignalcolors.h"

namespace {

constexpr int kNumBands = 3;
using Levels = std::array<double, kNumBands>;

/// Level of each band in numSlices equal parts of the track. This is the root mean square and
/// not the average, because a kick is short and loud. The average favors steady sounds.
std::vector<Levels> sliceLevels(const Waveform& waveform, int numSlices) {
    const int numFrames = waveform.getDataSize() / 2;
    std::vector<Levels> slices(numSlices);
    for (int slice = 0; slice < numSlices; ++slice) {
        const int first = static_cast<int>(static_cast<qint64>(slice) * numFrames / numSlices);
        const int stop = math_clamp(
                static_cast<int>(static_cast<qint64>(slice + 1) * numFrames / numSlices),
                first + 1,
                math_max(first + 1, numFrames));
        Levels& levels = slices[slice];
        levels.fill(0.0);
        for (int i = 2 * first; i < 2 * stop; i += 2) {
            const Levels frame{
                    static_cast<double>(math_max(waveform.getLow(i), waveform.getLow(i + 1))),
                    static_cast<double>(math_max(waveform.getMid(i), waveform.getMid(i + 1))),
                    static_cast<double>(math_max(waveform.getHigh(i), waveform.getHigh(i + 1)))};
            for (int band = 0; band < kNumBands; ++band) {
                levels[band] += frame[band] * frame[band];
            }
        }
        for (double& level : levels) {
            level = std::sqrt(level / (stop - first));
        }
    }
    return slices;
}

/// Finds the sections of a track. Returns the first slice of each section, and the number
/// of slices at the end.
///
/// The best split has the least variance inside of the sections, plus a fixed cost for each
/// section. So a section starts only where the sound changes enough to be worth that cost.
std::vector<int> findSections(const std::vector<Levels>& slices) {
    constexpr int kMinLength = 4;
    constexpr double kCost = 0.45;
    // Relative to the loudest band. Keeps the noise of a nearly silent band from counting.
    constexpr Levels kMinRange{0.01, 0.25, 0.15};

    const int numSlices = static_cast<int>(slices.size());
    Levels range{};
    for (const Levels& levels : slices) {
        for (int band = 0; band < kNumBands; ++band) {
            range[band] = math_max(range[band], levels[band]);
        }
    }
    const double loudest = *std::max_element(range.begin(), range.end());
    if (loudest <= 0.0 || numSlices < kMinLength) {
        return {0, numSlices};
    }
    // Running sums give the variance of any section without another loop.
    std::vector<Levels> sum(numSlices + 1, Levels{});
    std::vector<double> sumOfSquares(numSlices + 1, 0.0);
    for (int i = 0; i < numSlices; ++i) {
        sumOfSquares[i + 1] = sumOfSquares[i];
        for (int band = 0; band < kNumBands; ++band) {
            const double level =
                    slices[i][band] / math_max(range[band], kMinRange[band] * loudest);
            sum[i + 1][band] = sum[i][band] + level;
            sumOfSquares[i + 1] += level * level;
        }
    }
    std::vector<double> best(numSlices + 1, std::numeric_limits<double>::max());
    std::vector<int> start(numSlices + 1, 0);
    best[0] = 0.0;
    for (int stop = kMinLength; stop <= numSlices; ++stop) {
        for (int first = 0; first <= stop - kMinLength; ++first) {
            if (best[first] == std::numeric_limits<double>::max()) {
                continue;
            }
            double cost = best[first] + kCost + sumOfSquares[stop] - sumOfSquares[first];
            for (int band = 0; band < kNumBands; ++band) {
                const double total = sum[stop][band] - sum[first][band];
                cost -= total * total / (stop - first);
            }
            if (cost < best[stop]) {
                best[stop] = cost;
                start[stop] = first;
            }
        }
    }
    std::vector<int> sections{numSlices};
    while (sections.back() > 0) {
        sections.push_back(start[sections.back()]);
    }
    std::reverse(sections.begin(), sections.end());
    return sections;
}

/// Returns the band that gives a section its color: low while the bass plays, otherwise mid
/// or high, whichever leads.
int leadingBand(const Levels& section, const Levels& loudPart) {
    // Compared with the loud parts of the track, so that the color shows where the bass drops
    // out, whether a track has a lot of bass or a little.
    // The low band reaches up to 600 Hz, so a breakdown without a bass still has some level.
    constexpr double kBassPlays = 0.65;
    // Below this level the track has no real bass.
    constexpr double kMinBass = 0.35;
    // Highs are much quieter than mids in nearly all music.
    constexpr double kHighWeight = 2.0;
    if (section[0] >= kBassPlays * loudPart[0] &&
            loudPart[0] >= kMinBass * math_max(loudPart[1], loudPart[2])) {
        return 0;
    }
    return section[1] >= kHighWeight * section[2] ? 1 : 2;
}

} // anonymous namespace

namespace waveformOverviewRenderer {

QImage renderSections(ConstWaveformPointer pWaveform,
        const WaveformSignalColors& signalColors,
        QSize size,
        int barPitch) {
    if (pWaveform->getDataSize() < 2 || size.isEmpty() || barPitch < 2) {
        return QImage();
    }
    QImage image(size, QImage::Format_ARGB32_Premultiplied);
    image.fill(Qt::transparent);

    const int margin = barPitch;
    const int numBars = (size.width() - 2 * margin) / barPitch;
    const int fullHeight = size.height() - 2 * margin;
    if (numBars < 1 || fullHeight < 1) {
        return image;
    }

    // The sections do not depend on the width of the column.
    constexpr int kNumSlices = 96;
    const std::vector<Levels> slices = sliceLevels(*pWaveform, kNumSlices);
    const std::vector<int> sections = findSections(slices);

    // Not the maximum, so that one loud moment does not count as the loud part.
    Levels loudPart{};
    for (int band = 0; band < kNumBands; ++band) {
        std::vector<double> levels(kNumSlices);
        std::transform(slices.cbegin(), slices.cend(), levels.begin(), [band](const Levels& slice) {
            return slice[band];
        });
        const auto it = levels.begin() + kNumSlices * 9 / 10;
        std::nth_element(levels.begin(), it, levels.end());
        loudPart[band] = *it;
    }
    const QColor colors[kNumBands]{signalColors.getLowColor(),
            signalColors.getMidColor(),
            signalColors.getHighColor()};
    std::vector<int> bandOfSlice(kNumSlices, 0);
    for (std::size_t section = 1; section < sections.size(); ++section) {
        const int first = sections[section - 1];
        const int stop = sections[section];
        Levels level{};
        for (int slice = first; slice < stop; ++slice) {
            for (int band = 0; band < kNumBands; ++band) {
                level[band] += slices[slice][band] / (stop - first);
            }
        }
        std::fill(bandOfSlice.begin() + first,
                bandOfSlice.begin() + stop,
                leadingBand(level, loudPart));
    }

    const std::vector<Levels> bars = sliceLevels(*pWaveform, numBars);
    double loudest = 0.0;
    for (const Levels& bar : bars) {
        loudest = std::max({loudest, bar[0], bar[1], bar[2]});
    }
    if (loudest <= 0.0) {
        return image;
    }
    // Loudness varies little in modern music. The exponent makes the changes visible.
    constexpr double kContrast = 1.5;
    const int barWidth = math_max(1, barPitch * 2 / 3);
    QPainter painter(&image);
    for (int bar = 0; bar < numBars; ++bar) {
        const double level = *std::max_element(bars[bar].begin(), bars[bar].end()) / loudest;
        const int height = math_max(1,
                static_cast<int>(std::lround(std::pow(level, kContrast) * fullHeight)));
        const int slice = (2 * bar + 1) * kNumSlices / (2 * numBars);
        painter.fillRect(margin + bar * barPitch,
                margin + fullHeight - height,
                barWidth,
                height,
                colors[bandOfSlice[slice]]);
    }
    return image;
}

QImage render(ConstWaveformPointer pWaveform,
        mixxx::OverviewType type,
        const WaveformSignalColors& signalColors,
        bool mono) {
    const int dataSize = pWaveform->getDataSize();
    if (dataSize <= 0) {
        return QImage();
    }

    QImage image(dataSize / 2, 2 * 255, QImage::Format_ARGB32_Premultiplied);
    image.fill(QColor(0, 0, 0, 0).value());

    QPainter painter(&image);
    painter.translate(0.0, static_cast<double>(image.height()) / 2.0);

    if (type == mixxx::OverviewType::HSV) {
        drawWaveformPartHSV(&painter,
                pWaveform,
                nullptr,
                dataSize,
                signalColors,
                mono);
    } else if (type == mixxx::OverviewType::Filtered) {
        drawWaveformPartLMH(&painter,
                pWaveform,
                nullptr,
                dataSize,
                signalColors,
                mono);
    } else {
        drawWaveformPartRGB(&painter,
                pWaveform,
                nullptr,
                dataSize,
                signalColors,
                mono);
    }

    // Evaluate waveform ratio peak
    float peak = 1;
    for (int i = 0; i < dataSize; i += 2) {
        peak = math_max3(
                peak,
                static_cast<float>(pWaveform->getAll(i)),
                static_cast<float>(pWaveform->getAll(i + 1)));
    }
    // Normalize
    float diffGain = 0;
    if (peak > 1) {
        diffGain = 255 - peak - 1;
    }

    const int topLeft = static_cast<int>(mono ? diffGain * 2 : diffGain);
    const QRect sourceRect(0,
            topLeft,
            image.width(),
            image.height() -
                    2 * static_cast<int>(diffGain));
    QImage croppedImage = image.copy(sourceRect);
    // Copy image, otherwise QPainter crashes when we alter it.
    QImage normImage = croppedImage.scaled(image.size(),
            Qt::IgnoreAspectRatio,
            Qt::SmoothTransformation);

    return normImage;
}

void drawWaveformPartRGB(
        QPainter* pPainter,
        ConstWaveformPointer pWaveform,
        int* start,
        int end,
        const WaveformSignalColors& signalColors,
        bool mono) {
    ScopedTimer t(QStringLiteral("waveformOverviewRenderer::drawNextPixmapPartRGB"));
    int startVal = 0;
    if (start) {
        startVal = *start;
    }

    const QColor lowColor = signalColors.getRgbLowColor();
    const QColor midColor = signalColors.getRgbMidColor();
    const QColor highColor = signalColors.getRgbHighColor();
    QColor color;

    float lowColor_r = 0, lowColor_g = 0, lowColor_b = 0,
          midColor_r = 0, midColor_g = 0, midColor_b = 0,
          highColor_r = 0, highColor_g = 0, highColor_b = 0,
          all = 0, low = 0, mid = 0, high = 0,
          red = 0, green = 0, blue = 0, max = 0;

    lowColor.getRgbF(&lowColor_r, &lowColor_g, &lowColor_b);
    midColor.getRgbF(&midColor_r, &midColor_g, &midColor_b);
    highColor.getRgbF(&highColor_r, &highColor_g, &highColor_b);

    if (mono) {
        // Mono means we're going to paint from bottom to top with l+r.
        const qreal dy = pPainter->deviceTransform().dy();
        pPainter->resetTransform();
        // shift y0 to bottom
        pPainter->translate(0, 2 * dy);
        // flip y-axis
        pPainter->scale(1, -1);
        for (int i = startVal, x = startVal / 2; i < end; i += 2, ++x) {
            // Left
            all = pWaveform->getAll(i) + pWaveform->getAll(i + 1);
            low = pWaveform->getLow(i) + pWaveform->getLow(i + 1);
            mid = pWaveform->getMid(i) + pWaveform->getMid(i + 1);
            high = pWaveform->getHigh(i) + pWaveform->getHigh(i + 1);

            red = low * lowColor_r + mid * midColor_r + high * highColor_r;
            green = low * lowColor_g + mid * midColor_g + high * highColor_g;
            blue = low * lowColor_b + mid * midColor_b + high * highColor_b;
            // Normalize
            max = math_max3(red, green, blue);
            // Draw
            if (max > 0.0) {
                color.setRgbF(static_cast<float>(red / max),
                        static_cast<float>(green / max),
                        static_cast<float>(blue / max));
                pPainter->setPen(color);
                pPainter->drawLine(x, static_cast<int>(all), x, 0);
            }
        }
    } else { // stereo
        for (int i = startVal, x = startVal / 2; i < end; i += 2, ++x) {
            // Left
            all = pWaveform->getAll(i);
            low = pWaveform->getLow(i);
            mid = pWaveform->getMid(i);
            high = pWaveform->getHigh(i);

            red = low * lowColor_r + mid * midColor_r + high * highColor_r;
            green = low * lowColor_g + mid * midColor_g + high * highColor_g;
            blue = low * lowColor_b + mid * midColor_b + high * highColor_b;
            // Normalize
            max = math_max3(red, green, blue);
            // Draw
            if (max > 0.0) {
                color.setRgbF(static_cast<float>(red / max),
                        static_cast<float>(green / max),
                        static_cast<float>(blue / max));
                pPainter->setPen(color);
                pPainter->drawLine(x, static_cast<int>(-all), x, 0);
            }

            // Right
            all = pWaveform->getAll(i + 1);
            low = pWaveform->getLow(i + 1);
            mid = pWaveform->getMid(i + 1);
            high = pWaveform->getHigh(i + 1);

            red = low * lowColor_r + mid * midColor_r + high * highColor_r;
            green = low * lowColor_g + mid * midColor_g + high * highColor_g;
            blue = low * lowColor_b + mid * midColor_b + high * highColor_b;

            max = math_max3(red, green, blue);

            if (max > 0.0) {
                color.setRgbF(static_cast<float>(red / max),
                        static_cast<float>(green / max),
                        static_cast<float>(blue / max));
                pPainter->setPen(color);
                pPainter->drawLine(x, 0, x, static_cast<int>(all));
            }
        }
    }

    if (start) {
        *start = end;
    }
}

void drawWaveformPartLMH(
        QPainter* pPainter,
        ConstWaveformPointer pWaveform,
        int* start,
        int end,
        const WaveformSignalColors& signalColors,
        bool mono) {
    ScopedTimer t(QStringLiteral("waveformOverviewRenderer::drawNextPixmapPartLMH"));
    const QColor lowColor = signalColors.getLowColor();
    const QColor midColor = signalColors.getMidColor();
    const QColor highColor = signalColors.getHighColor();
    int startVal = 0;
    if (start) {
        startVal = *start;
    }

    if (mono) {
        // Mono means we're going to paint from bottom to top with l+r.
        const qreal dy = pPainter->deviceTransform().dy();
        pPainter->resetTransform();
        // shift y0 to bottom
        pPainter->translate(0, 2 * dy);
        // flip y-axis
        pPainter->scale(1, -1);

        for (int i = startVal, x = startVal / 2; i < end; i += 2, ++x) {
            x = i / 2;
            pPainter->setPen(lowColor);
            pPainter->drawLine(QPoint(x, 0),
                    QPoint(x, pWaveform->getLow(i) + pWaveform->getLow(i + 1)));

            pPainter->setPen(midColor);
            pPainter->drawLine(QPoint(x, 0),
                    QPoint(x, pWaveform->getMid(i) + pWaveform->getMid(i + 1)));

            pPainter->setPen(highColor);
            pPainter->drawLine(QPoint(x, 0),
                    QPoint(x, pWaveform->getHigh(i) + pWaveform->getHigh(i + 1)));
        }
    } else { // stereo
        for (int i = startVal, x = startVal / 2; i < end; i += 2, ++x) {
            x = i / 2;
            pPainter->setPen(lowColor);
            pPainter->drawLine(QPoint(x, -pWaveform->getLow(i)),
                    QPoint(x, pWaveform->getLow(i + 1)));

            pPainter->setPen(midColor);
            pPainter->drawLine(QPoint(x, -pWaveform->getMid(i)),
                    QPoint(x, pWaveform->getMid(i + 1)));

            pPainter->setPen(highColor);
            pPainter->drawLine(QPoint(x, -pWaveform->getHigh(i)),
                    QPoint(x, pWaveform->getHigh(i + 1)));
        }
    }

    if (start) {
        *start = end;
    }
}

void drawWaveformPartHSV(
        QPainter* pPainter,
        ConstWaveformPointer pWaveform,
        int* start,
        int end,
        const WaveformSignalColors& signalColors,
        bool mono) {
    ScopedTimer t(QStringLiteral("waveformOverviewRenderer::drawNextPixmapPartHSV"));
    int startVal = 0;
    if (start) {
        startVal = *start;
    }

    float h = 0, s = 0, v = 0, lo = 0, hi = 0, total = 0;
    // Get HSV of low color.
    const QColor lowColor = signalColors.getLowColor();
    lowColor.getHsvF(&h, &s, &v);
    QColor color;

    unsigned char low[2] = {0, 0};
    unsigned char high[2] = {0, 0};
    unsigned char mid[2] = {0, 0};
    unsigned char all[2] = {0, 0};

    if (mono) {
        // Mono means we're going to paint from bottom to top with l+r.
        const qreal dy = pPainter->deviceTransform().dy();
        pPainter->resetTransform();
        // shift y0 to bottom
        pPainter->translate(0, 2 * dy);
        // flip y-axis
        pPainter->scale(1, -1);
    }

    for (int i = startVal, x = startVal / 2; i < end; i += 2, ++x) {
        x = i / 2;
        all[0] = pWaveform->getAll(i);
        all[1] = pWaveform->getAll(i + 1);

        if (!all[0] && !all[1]) {
            continue;
        }

        low[0] = pWaveform->getLow(i);
        low[1] = pWaveform->getLow(i + 1);
        mid[0] = pWaveform->getMid(i);
        mid[1] = pWaveform->getMid(i + 1);
        high[0] = pWaveform->getHigh(i);
        high[1] = pWaveform->getHigh(i + 1);

        total = (low[0] + low[1] + mid[0] + mid[1] +
                        high[0] + high[1]) *
                1.2f;

        // Prevent division by zero
        if (total > 0) {
            // Normalize low and high
            // (mid not need, because it not change the color)
            lo = (low[0] + low[1]) / total;
            hi = (high[0] + high[1]) / total;
        } else {
            lo = hi = 0.0;
        }

        // Set color
        color.setHsvF(h, 1.0f - hi, 1.0f - lo);

        if (mono) {
            pPainter->setPen(color);
            pPainter->drawLine(QPoint(i / 2, 0),
                    QPoint(i / 2, all[0] + all[1]));
        } else {
            pPainter->setPen(color);
            pPainter->drawLine(QPoint(i / 2, -all[0]),
                    QPoint(i / 2, all[1]));
        }
    }

    if (start) {
        *start = end;
    }
}

} // namespace waveformOverviewRenderer
