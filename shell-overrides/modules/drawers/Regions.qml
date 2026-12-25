pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Caelestia.Config
import qs.modules.bar as Bar

Region {
    id: root

    required property Bar.BarWrapper bar
    required property Panels panels
    required property var win

    readonly property real borderThickness: win.contentItem.Config.border.thickness
    readonly property real clampedThickness: win.contentItem.Config.border.clampedThickness
    readonly property real edgeThickness: win.dragMaskPadding > 0 ? clampedThickness + win.dragMaskPadding : 0

    width: bar.clampedWidth + win.dragMaskPadding
    height: win.height

    Region {
        width: root.win.width
        height: root.edgeThickness
    }

    Region {
        y: root.win.height - height
        width: root.win.width
        height: root.edgeThickness
    }

    Region {
        x: root.win.width - width
        width: root.edgeThickness
        height: root.win.height
    }

    R {
        panel: root.panels.dashboard
        active: root.win.screenState.dashboard && panel.visible
        y: 0
        height: active ? panel.height * (1 - root.panels.dashboard.offsetScale) + root.borderThickness : 0
    }

    R {
        panel: root.panels.launcher
        active: root.win.screenState.launcher && panel.visible
        y: root.win.height - height
        height: active ? panel.height * (1 - root.panels.launcher.offsetScale) + root.borderThickness : 0
    }

    R {
        id: sessionRegion

        panel: root.panels.sessionWrapper
        active: root.win.screenState.session && root.panels.session.visible
        x: root.win.width - width
        width: active ? panel.width * (1 - root.panels.session.offsetScale) + root.borderThickness + sidebarRegion.width : 0
    }

    R {
        id: sidebarRegion

        panel: root.panels.sidebar
        active: root.win.screenState.sidebar && panel.visible
        x: root.win.width - width
        width: active ? panel.width * (1 - root.panels.sidebar.offsetScale) + root.borderThickness : 0
    }

    R {
        panel: root.panels.osdWrapper
        active: root.win.screenState.osd && root.panels.osd.visible
        x: root.win.width - width
        width: active ? panel.width * (1 - root.panels.osd.offsetScale) + root.borderThickness + sessionRegion.width : 0
    }

    R {
        panel: root.panels.notifications
        y: 0
        height: active ? panel.height + root.borderThickness : 0
    }

    R {
        panel: root.panels.utilities
        active: root.win.screenState.utilities && panel.visible
        y: root.win.height - height
        height: active ? panel.height * (1 - root.panels.utilities.offsetScale) + root.borderThickness : 0
    }

    R {
        panel: root.panels.popoutsWrapper
        active: root.panels.popouts.hasCurrent && panel.visible
        width: active ? panel.width * (1 - root.panels.popoutsWrapper.offsetScale) : 0
    }

    component R: Region {
        required property Item panel
        property bool active: panel.visible

        x: panel.x + root.bar.implicitWidth
        y: panel.y + root.borderThickness
        width: active ? Math.max(0, panel.width) : 0
        height: active ? Math.max(0, panel.height) : 0
    }
}
