#pragma once

#include "ClientEndpoint.h"
#include "Widgets/Input/SComboBox.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

/** The server address on both login forms: pick a known one, or type another. */
namespace ServerPicker
{
	inline FString Label(const FString& Address)
	{
		return FString::Printf(TEXT("%s  (%s)"), Address == TEXT("127.0.0.1") ? TEXT("This device") : TEXT("PC on my network"), *Address);
	}

	inline TSharedRef<SWidget> Make(const FSlateFontInfo& Font, const FMargin& Padding)
	{
		// The combo box keeps a pointer to its list, so the list has to outlive it.
		static TArray<TSharedPtr<FString>> Options;
		Options.Reset();
		Options.Add(MakeShared<FString>(TEXT("127.0.0.1")));
		for (const FString& Address : ClientEndpoint::Servers())
		{
			Options.Add(MakeShared<FString>(Address));
		}

		return SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 2)
			[
				SNew(SComboBox<TSharedPtr<FString>>)
				.OptionsSource(&Options)
				.OnGenerateWidget_Lambda([Font, Padding](TSharedPtr<FString> Item)
				{
					return SNew(STextBlock).Font(Font).Margin(Padding).Text(FText::FromString(Label(*Item)));
				})
				.OnSelectionChanged_Lambda([](TSharedPtr<FString> Item, ESelectInfo::Type)
				{
					if (Item) { ClientEndpoint::SaveHost(*Item); }
				})
				[
					SNew(STextBlock).Font(Font).Margin(Padding)
					.Text_Lambda([]() { return FText::FromString(TEXT("Choose a server")); })
				]
			]
			+ SVerticalBox::Slot().AutoHeight()
			[
				SNew(SEditableTextBox).Font(Font).Padding(Padding)
				.HintText(FText::FromString(TEXT("Server address")))
				.Text_Lambda([]() { return FText::FromString(ClientEndpoint::Typed()); })
				.OnTextChanged_Lambda([](const FText& Text) { ClientEndpoint::SaveHost(Text.ToString()); })
			];
	}
}
