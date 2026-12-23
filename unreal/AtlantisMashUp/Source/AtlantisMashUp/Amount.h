#pragma once

#include "CoreMinimal.h"

/** A whole number as the player reads it, the same on every device: 1,250. (FText::AsNumber follows the device's language.) */
inline FString Amount(int64 Value)
{
	FString Out = FString::Printf(TEXT("%lld"), Value);
	for (int32 At = Out.Len() - 3; At > (Value < 0 ? 1 : 0); At -= 3) { Out.InsertAt(At, TEXT(',')); }
	return Out;
}
