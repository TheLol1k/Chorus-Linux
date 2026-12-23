import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Timer {
        interval: 8000
        running: true
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0b1020"
            Column {
                anchors.centerIn: parent
                spacing: 14
                Image {
                    source: "choros-logo.svg"
                    width: 96
                    height: 96
                    anchors.horizontalCenter: parent.horizontalCenter
                }
                Text {
                    text: "ChorOS (Linux Chorus)"
                    color: "#00f5d4"
                    font.pixelSize: 28
                    font.bold: true
                    anchors.horizontalCenter: parent.horizontalCenter
                }
                Text {
                    text: "Производительность CachyOS + свобода Arch Linux.\nКрасивый загрузчик Limine и готовый AUR через yay."
                    color: "#cbd5e1"
                    font.pixelSize: 15
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0e1326"
            Column {
                anchors.centerIn: parent
                spacing: 12
                Text {
                    text: "Всё нужное из коробки"
                    color: "#38bdf8"
                    font.pixelSize: 26
                    font.bold: true
                    anchors.horizontalCenter: parent.horizontalCenter
                }
                Text {
                    text: "Astra / Floria / Firefox, Dolphin, Mousepad, KCalc, KolourPaint,\nGParted, Gwenview, VLC и драйверы под любое железо."
                    color: "#cbd5e1"
                    font.pixelSize: 15
                    horizontalAlignment: Text.AlignHCenter
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }
        }
    }
}
