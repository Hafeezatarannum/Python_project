import re

class DNAParser:
    ALPHABET = set(['A', 'T', 'G', 'C'])

    @classmethod
    def parse(cls, raw_input, clean_invalid=True):
        """
        Parses raw text or FASTA content into a clean DNA sequence.
        Returns a dict containing cleaned sequence, validation status, and statistics.
        """
        if not raw_input:
            return {
                'valid': False,
                'error': 'DNA sequence input is empty.',
                'sequence': '',
                'length': 0,
                'counts': {'A': 0, 'T': 0, 'G': 0, 'C': 0},
                'gc_content': 0.0,
                'at_content': 0.0
            }

        lines = raw_input.strip().splitlines()
        sequence_lines = []
        header = None

        for line in lines:
            line_str = line.strip()
            if line_str.startswith('>'):
                if header is None:
                    header = line_str[1:]
                continue
            sequence_lines.append(line_str)

        raw_sequence = "".join(sequence_lines).upper()

        # Extract only alphabet characters & filter
        raw_sequence = re.sub(r'[\s\d]', '', raw_sequence)

        invalid_chars = set()
        cleaned_chars = []

        for ch in raw_sequence:
            if ch in cls.ALPHABET:
                cleaned_chars.append(ch)
            else:
                invalid_chars.add(ch)

        cleaned_sequence = "".join(cleaned_chars)
        is_strictly_valid = len(invalid_chars) == 0 and len(cleaned_sequence) > 0

        if not clean_invalid and not is_strictly_valid:
            return {
                'valid': False,
                'error': f"Invalid characters found in sequence: {', '.join(sorted(list(invalid_chars)))}",
                'header': header,
                'sequence': raw_sequence,
                'length': len(raw_sequence),
                'counts': {'A': 0, 'T': 0, 'G': 0, 'C': 0},
                'gc_content': 0.0,
                'at_content': 0.0
            }

        if len(cleaned_sequence) == 0:
            return {
                'valid': False,
                'error': 'No valid DNA nucleotides (A, T, G, C) found in input.',
                'sequence': '',
                'length': 0,
                'counts': {'A': 0, 'T': 0, 'G': 0, 'C': 0},
                'gc_content': 0.0,
                'at_content': 0.0
            }

        # Calculate statistics
        counts = {
            'A': cleaned_sequence.count('A'),
            'T': cleaned_sequence.count('T'),
            'G': cleaned_sequence.count('G'),
            'C': cleaned_sequence.count('C')
        }
        total_len = len(cleaned_sequence)
        gc_count = counts['G'] + counts['C']
        at_count = counts['A'] + counts['T']

        gc_content = round((gc_count / total_len) * 100, 2)
        at_content = round((at_count / total_len) * 100, 2)

        return {
            'valid': True,
            'header': header,
            'sequence': cleaned_sequence,
            'length': total_len,
            'counts': counts,
            'gc_content': gc_content,
            'at_content': at_content,
            'invalid_chars': sorted(list(invalid_chars)),
            'cleaned': len(invalid_chars) > 0
        }
