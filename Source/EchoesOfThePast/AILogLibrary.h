#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "AILogLibrary.generated.h"

UCLASS()
class ECHOESOFTHEPAST_API UAILogLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Creates Saved/AILogs/<FileName> with the header line. Fails (returns false) if the file already exists: logs are never overwritten. */
	UFUNCTION(BlueprintCallable, Category = "AI Log")
	static bool CreateAILogFile(const FString& FileName, const FString& HeaderLine, FString& FullPath);

	/** Appends lines to an existing log in Saved/AILogs/. Fails if the file does not exist (no header). */
	UFUNCTION(BlueprintCallable, Category = "AI Log")
	static bool AppendLinesToAILog(const FString& FileName, const TArray<FString>& Lines);
};