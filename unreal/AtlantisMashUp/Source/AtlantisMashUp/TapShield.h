#pragma once

#include "Widgets/SCompoundWidget.h"

/**
 * Nothing that lands on a menu or a button reaches the map under it. A widget gets a tap as a mouse press, a second quick
 * press (a double click) or a touch, and every one it leaves unhandled falls through to the game and walks the hero.
 */
#define BLOCK_MAP_TAPS() \
	virtual FReply OnMouseButtonDoubleClick(const FGeometry& Geometry, const FPointerEvent& Event) override { return OnMouseButtonDown(Geometry, Event); } \
	virtual FReply OnTouchStarted(const FGeometry& Geometry, const FPointerEvent& Event) override { return OnMouseButtonDown(Geometry, Event); } \
	virtual FReply OnTouchMoved(const FGeometry& Geometry, const FPointerEvent& Event) override { return OnMouseMove(Geometry, Event); } \
	virtual FReply OnTouchEnded(const FGeometry& Geometry, const FPointerEvent& Event) override { return OnMouseButtonUp(Geometry, Event); }

/** Wraps a panel: what its own buttons do not take stops here. */
class STapShield : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(STapShield) {}
		SLATE_DEFAULT_SLOT(FArguments, Content)
	SLATE_END_ARGS()

	void Construct(const FArguments& Args) { ChildSlot [ Args._Content.Widget ]; }
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
	BLOCK_MAP_TAPS()
};
