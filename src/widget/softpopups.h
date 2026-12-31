#pragma once

#include <QObject>

/// Gives the popups of a skin (menus and the lists of combo boxes) round corners and
/// a shadow. The skin draws both as a border image, so the window has to be
/// transparent. Skins enable this with <SoftPopups>12</SoftPopups>, where the number
/// is the width of that border.
class SoftPopups : public QObject {
    Q_OBJECT
  public:
    SoftPopups(int borderWidth, QObject* pParent);

    bool eventFilter(QObject* pObject, QEvent* pEvent) override;

  private:
    const int m_borderWidth;
};
