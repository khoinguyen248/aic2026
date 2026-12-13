// Design tokens: a dark screening-room theme. Frames are the content; the interface stays
// near-black so keyframes read at their true colour, and red is kept for the primary action
// and the current selection. The same values are mirrored as CSS variables in App.css.
import { theme } from 'antd'

export const palette = {
  bg: '#0b0b0d',
  surface1: '#141416',
  surface2: '#1c1c1f',
  surface3: '#26262a',
  border: '#2e2e33',
  text: '#ededef',
  text2: '#a9a9b2',
  text3: '#8a8a94',
  accent: '#e3262e',
  accentHover: '#f23a41',
  accentText: '#ff6b6f',
}

export const aicTheme = {
  algorithm: theme.darkAlgorithm,
  token: {
    colorPrimary: palette.accent,
    colorInfo: '#4c9cff',
    colorSuccess: '#46c37b',
    colorWarning: '#f0a83a',
    colorError: '#ff5a5f',
    colorLink: palette.text,
    colorBgBase: palette.bg,
    colorBgLayout: palette.bg,
    colorBgContainer: palette.surface1,
    colorBgElevated: palette.surface2,
    colorBorder: palette.border,
    colorBorderSecondary: '#232327',
    colorText: palette.text,
    colorTextSecondary: palette.text2,
    colorTextTertiary: palette.text3,
    colorTextQuaternary: '#6c6c75',
    borderRadius: 6,
    borderRadiusLG: 8,
    borderRadiusSM: 4,
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
    fontSize: 14,
    controlHeight: 36,
    motionDurationMid: '0.18s',
  },
  components: {
    Button: { fontWeight: 600, primaryShadow: 'none', defaultShadow: 'none' },
    // Focus on fields is a light neutral, so red keeps meaning action, selection or error.
    Input: { activeBorderColor: '#a9a9b2', hoverBorderColor: '#55555d', activeShadow: '0 0 0 2px rgba(237, 237, 239, 0.12)' },
    InputNumber: { activeBorderColor: '#a9a9b2', hoverBorderColor: '#55555d', activeShadow: '0 0 0 2px rgba(237, 237, 239, 0.12)' },
    Select: { activeBorderColor: '#a9a9b2', hoverBorderColor: '#55555d', activeOutlineColor: 'rgba(237, 237, 239, 0.12)', optionSelectedBg: '#2e2e33' },
    Drawer: { colorBgElevated: palette.surface1 },
    Modal: { contentBg: palette.surface1, headerBg: palette.surface1 },
    Table: { headerBg: palette.surface2, rowHoverBg: '#1a1a1d' },
    Tabs: { inkBarColor: palette.accent, itemSelectedColor: palette.text, itemHoverColor: palette.text },
    Segmented: { itemSelectedBg: palette.text, itemSelectedColor: '#0b0b0d', trackBg: palette.surface2 },
    Tag: { defaultBg: palette.surface2 },
  },
}
