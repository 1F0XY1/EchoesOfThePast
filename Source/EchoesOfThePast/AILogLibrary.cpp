#include "AILogLibrary.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

static FString AILogPath(const FString& FileName)
{
	return FPaths::ProjectSavedDir() / TEXT("AILogs") / FPaths::MakeValidFileName(FileName);
}

bool UAILogLibrary::CreateAILogFile(const FString& FileName, const FString& HeaderLine, FString& FullPath)
{
	const FString Path = AILogPath(FileName);
	FullPath = FPaths::ConvertRelativePathToFull(Path);
	if (IFileManager::Get().FileExists(*Path))
	{
		return false; // never overwrite a raw log
	}
	return FFileHelper::SaveStringToFile(HeaderLine + LINE_TERMINATOR, *Path,
		FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}

bool UAILogLibrary::AppendLinesToAILog(const FString& FileName, const TArray<FString>& Lines)
{
	const FString Path = AILogPath(FileName);
	if (!IFileManager::Get().FileExists(*Path))
	{
		return false; // CreateAILogFile was not called or failed
	}
	if (Lines.Num() == 0)
	{
		return true;
	}
	FString Text;
	for (const FString& Line : Lines)
	{
		Text += Line + LINE_TERMINATOR;
	}
	return FFileHelper::SaveStringToFile(Text, *Path,
		FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
		&IFileManager::Get(), FILEWRITE_Append);
}