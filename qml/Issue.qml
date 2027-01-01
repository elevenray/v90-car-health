// One issue in full.
import QtQuick 2.0

Rectangle {
    id: card
    property var page
    property var issue
    property var readings: page.evidence(issue.id)
    height: words.height + 44
    radius: 16
    color: "#17474d"

    Column {
        id: words
        x: 22; y: 22; width: parent.width - 44
        spacing: 16
        Column {
            width: parent.width; spacing: 4
            Text { text: (issue.id.indexOf("tire") === 0 ? "" : issue.id + " · ") + issue.system; textFormat: Text.PlainText; color: page.tint(issue.level); font.pixelSize: 24 }
            Words { text: issue.name; font.pixelSize: 34 }
        }
        Words { text: issue.urgency; font.pixelSize: 26 }
        Words { visible: issue.meaning !== ""; text: issue.meaning; color: "#cfe0df" }
        Column {
            width: parent.width; visible: card.readings.length > 0
            Words { text: "Readings behind it"; font.pixelSize: 28 }
            Repeater { model: card.readings; Entry { width: words.width; name: modelData[0]; value: modelData[1] } }
            Item { width: 1; height: 8 }
            Text { visible: !card.page.real; text: "Sample readings"; color: "#a9c6c6"; font.pixelSize: 20 }
        }
        Column {
            width: parent.width; spacing: 4; visible: issue.causes.length > 0
            Words { text: "Likely causes"; font.pixelSize: 28 }
            Repeater { model: issue.causes; Point { width: words.width; mark: "•"; text: modelData } }
        }
        Column {
            width: parent.width; spacing: 4
            Words { text: "What to check first"; font.pixelSize: 28 }
            Repeater { model: issue.first; Point { width: words.width; mark: (index + 1) + "."; text: modelData } }
        }
    }
}
