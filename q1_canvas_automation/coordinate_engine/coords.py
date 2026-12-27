"""Coordinate calculation engine accounting for DPR, viewport scaling, canvas offsets, and drift."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CanvasMetrics:
    logical_width: float
    logical_height: float
    backing_width: float
    backing_height: float
    css_left: float
    css_top: float
    css_width: float
    css_height: float
    device_pixel_ratio: float = 1.0
    scroll_x: float = 0.0
    scroll_y: float = 0.0


@dataclass(frozen=True)
class GridLayout:
    margin_x: float = 40.0
    margin_y: float = 36.0
    cell_gap: float = 16.0
    cols: int = 4
    rows: int = 3
    logical_width: float = 720.0
    logical_height: float = 420.0

    @property
    def cell_width(self) -> float:
        return (self.logical_width - self.margin_x * 2 - self.cell_gap * (self.cols - 1)) / self.cols

    @property
    def cell_height(self) -> float:
        return (self.logical_height - self.margin_y * 2 - self.cell_gap * (self.rows - 1)) / self.rows


@dataclass(frozen=True)
class ViewportPoint:
    client_x: float
    client_y: float
    backing_x: int
    backing_y: int
    logical_x: float
    logical_y: float


class CoordinateEngine:
    """Computes exact pointer & backing-store coordinates across DPR and viewport scaling."""

    def __init__(self, layout: GridLayout | None = None) -> None:
        self.layout = layout or GridLayout()

    def cell_center_viewport(
        self,
        col: int,
        row: int,
        metrics: CanvasMetrics,
        drift_x: float = 0.0,
        drift_y: float = 0.0,
    ) -> ViewportPoint:
        if not (0 <= col < self.layout.cols and 0 <= row < self.layout.rows):
            raise ValueError(f"Grid cell ({col}, {row}) out of bounds")
        if metrics.css_width <= 0 or metrics.css_height <= 0:
            raise ValueError("Canvas CSS dimensions must be positive")
        if metrics.device_pixel_ratio <= 0:
            raise ValueError("device_pixel_ratio must be positive")

        cell_x = self.layout.margin_x + col * (self.layout.cell_width + self.layout.cell_gap) + drift_x
        cell_y = self.layout.margin_y + row * (self.layout.cell_height + self.layout.cell_gap) + drift_y

        logical_x = cell_x + self.layout.cell_width / 2.0
        logical_y = cell_y + self.layout.cell_height / 2.0

        scale_x = metrics.css_width / metrics.logical_width
        scale_y = metrics.css_height / metrics.logical_height

        # Viewport CSS coordinates relative to browser visible area
        client_x = metrics.css_left + logical_x * scale_x
        client_y = metrics.css_top + logical_y * scale_y

        # Backing-store pixel coordinates (account for devicePixelRatio)
        backing_scale_x = metrics.backing_width / metrics.logical_width
        backing_scale_y = metrics.backing_height / metrics.logical_height
        backing_x = round(logical_x * backing_scale_x)
        backing_y = round(logical_y * backing_scale_y)

        return ViewportPoint(
            client_x=round(client_x, 2),
            client_y=round(client_y, 2),
            backing_x=backing_x,
            backing_y=backing_y,
            logical_x=round(logical_x, 2),
            logical_y=round(logical_y, 2),
        )

    def drag_target_x(self, start: ViewportPoint, delta_logical_x: float, metrics: CanvasMetrics) -> float:
        """Converts a logical X-axis drag distance (e.g. +15px) into CSS clientX target."""
        scale_x = metrics.css_width / metrics.logical_width
        return round(start.client_x + delta_logical_x * scale_x, 2)

