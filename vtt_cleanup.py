import sys
import re

def clean_text(text):
    # Replace HTML-like entities with their corresponding characters
    text = re.sub(r'&#(\d+);', lambda m: chr(int(m.group(1))), text)
    return text

def process_vtt(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    uuid_pattern = r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
    speaker_pattern = re.compile(r'<v ([^>]+)>')
    transcript = []
    current_speaker = None

    for line in lines:
        match = speaker_pattern.search(line)
        if match:
            current_speaker = clean_text(' '.join(match.group(1).split()[:]))
            line = line.replace(f'<v {match.group(1)}>', '')
        cleaned_line = clean_text(line.strip()).replace(f'</v>', '')
        if current_speaker:
            if transcript and transcript[-1].startswith(current_speaker + ':'):
                # Append to the last line if it's a continuation of the same speaker
                transcript[-1] = transcript[-1] + ' ' + cleaned_line
            else:
                # Start a new line with the speaker's name and their text
                transcript.append(f"{current_speaker}: {cleaned_line}")
            current_speaker = None
        elif '-->' in line:
            continue
        elif cleaned_line == '' or cleaned_line == 'WEBVTT':
            continue
        elif re.match(uuid_pattern, cleaned_line):
            continue
    return transcript

def main():
    if len(sys.argv) != 3:
        print("Usage: python script.py <path_to_input.vtt> <path_to_output.txt>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    transcript = process_vtt(input_file)

    with open(output_file, 'w', encoding='utf-8') as file:
        for line in transcript:
            file.write(line + '\n')

    print(f"Transcript has been written to {output_file}")

if __name__ == "__main__":
    main()
