#include "widget/softpopups.h"

#include <QAbstractItemView>
#include <QApplication>
#include <QComboBox>
#include <QEvent>
#include <QMenu>
#include <algorithm>

#include "moc_softpopups.cpp"

namespace {

/// The space between a combo box and its list.
constexpr int kComboBoxGap = 2;

void makeTransparent(QWidget* pPopup) {
    pPopup->setWindowFlags(pPopup->windowFlags() |
            Qt::FramelessWindowHint | Qt::NoDropShadowWindowHint);
    pPopup->setAttribute(Qt::WA_TranslucentBackground);
}

} // anonymous namespace

SoftPopups::SoftPopups(int borderWidth, QObject* pParent)
        : QObject(pParent),
          m_borderWidth(borderWidth) {
    qApp->installEventFilter(this);
    // The menu bar is older than the skin.
    const QWidgetList widgets = QApplication::allWidgets();
    for (QWidget* pWidget : widgets) {
        if (qobject_cast<QMenu*>(pWidget)) {
            makeTransparent(pWidget);
        }
    }
}

bool SoftPopups::eventFilter(QObject* pObject, QEvent* pEvent) {
    if (pEvent->type() != QEvent::Polish && pEvent->type() != QEvent::Show) {
        return false;
    }
    auto* pPopup = qobject_cast<QWidget*>(pObject);
    if (!pPopup || pPopup->windowType() != Qt::Popup) {
        return false;
    }
    const auto* pComboBox = qobject_cast<QComboBox*>(pPopup->parentWidget());
    if (!pComboBox && !qobject_cast<QMenu*>(pPopup)) {
        return false;
    }

    if (pEvent->type() == QEvent::Polish) {
        // The first polish event comes before the native window exists.
        makeTransparent(pPopup);
        return false;
    }

    // Line up what is inside the border, not the shadow around it.
    QRect rect = pPopup->geometry();
    if (pComboBox) {
        const QPoint topLeft = pComboBox->mapToGlobal(QPoint());
        const bool above = rect.top() < topLeft.y();
        rect.setLeft(topLeft.x() - m_borderWidth);
        const QAbstractItemView* pView = pComboBox->view();
        const int frame = pView->width() - pView->viewport()->width();
        const int content = pView->sizeHintForColumn(0) + frame;
        rect.setWidth(std::max(content, pComboBox->width() + 2 * m_borderWidth));
        if (above) {
            rect.moveBottom(topLeft.y() - 1 - kComboBoxGap + m_borderWidth);
        } else {
            rect.moveTop(topLeft.y() + pComboBox->height() + kComboBoxGap - m_borderWidth);
        }
        pPopup->setGeometry(rect);
    } else {
        pPopup->move(rect.topLeft() - QPoint(m_borderWidth, m_borderWidth));
    }
    return false;
}
